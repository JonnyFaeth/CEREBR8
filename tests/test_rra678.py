import unittest
from random import Random
from cerebr8.rra_transfer import search,make_world,rows6
from cerebr8.rra_continuous import prior,update,mv,dot,make_system,solve7,evaluate7,rows7
from cerebr8.rra_delayed import Bandit,tasks8,ACTIONS

class TestRRA678(unittest.TestCase):
    def test_search_budget_and_simple_exact(self):
        xs=list(range(28));ys=[3*x*x+5 for x in xs]
        fit,work,*_=search(xs,ys,16,[],40000)
        self.assertIsNotNone(fit);self.assertLessEqual(work,40000)
        self.assertLess(fit[3],1e-10)
    def test_coordinate_metadata(self):
        a=make_world(Random(1),"novel","a",1)
        self.assertTrue(a[4]);self.assertTrue(all(0<=x<64 for x in a[0]))
        self.assertTrue(all(64<=x<128 for x in a[2]))
    def test_rank_one_update(self):
        A=prior(2);v=[1.,0.]
        B=update(A,v)
        self.assertAlmostEqual(B[0][0],1/1.1)
        self.assertAlmostEqual(B[1][1],10.)
    def test_continuous_query_accounting(self):
        s=make_system(Random(10),"linear",.02);a=[];b=[]
        def obs(i):a.append(i);return s.vals[i]
        def val(i):b.append(i);return s.val_y[i]
        r=solve7(s.pool,obs,s.validation,val,s.sigma,"sampled",5)
        self.assertEqual(len(a),len(set(a)));self.assertEqual(len(b),len(set(b)))
        self.assertEqual(r["observations"],len(a)+len(b))
        self.assertIn(len(a),(6,12,18))
    def test_delay_no_future_feedback(self):
        b=Bandit();ctx=(1,.02);a=b.choose(ctx,True)
        b.submit(0,ctx,a,123,True)
        self.assertEqual(b.advance(2,True),0)
        self.assertEqual(b.stats[ctx][a][0],0)
        self.assertNotEqual(b.choose(ctx,True),a)
        self.assertEqual(b.advance(3,True),1)
        self.assertEqual(b.stats[ctx][a],[1,123.])
    def test_frozen_does_not_update(self):
        b=Bandit(True);ctx=(1,.02)
        b.submit(47,ctx,"random",42,True)
        self.assertEqual(b.advance(50,False),0)
        self.assertEqual(b.stats[ctx]["random"][0],0)
    def test_stream_shift(self):
        t=tasks8(800)
        self.assertEqual(len(t),144)
        self.assertEqual(sum(p==1 for _,p,s in t[48:]),72)
        self.assertEqual(sum(s.sigma==.12 for _,p,s in t[48:]),72)
        self.assertEqual(sum(s.kind in ("cubic","tanh") for _,p,s in t[48:]),20)
if __name__=="__main__":unittest.main()
