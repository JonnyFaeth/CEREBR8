import unittest
from random import Random
from cerebr8.rra_flexibility import plan_search
from cerebr8.rra_verification import new_world,model10,quantile,execute10
from cerebr8.rra_audit import decision_penalty,AuditSelector,tasks11

class TestRRA91011(unittest.TestCase):
    def test_reset_budget(self):
        xs=list(range(28)); ys=[Random(i).randint(-1000,1000) for i in xs]
        result=plan_search(xs,ys,(),40000,"reset",False)
        self.assertLessEqual(result[1],40000)
        self.assertEqual(result[3],2)
    def test_quantile(self):
        self.assertEqual(quantile(list(range(12))),11)
    def test_gate_independent_and_fixed_budget(self):
        w=new_world(Random(1),"linear",.02);s=w.system
        train=[];val=[]
        def obs(i):train.append(i);return s.vals[i]
        def validate(i):
            self.assertEqual(len(train),18)
            val.append(i);return s.val_y[i]
        predict,r=model10(s.pool,obs,s.validation,validate,s.sigma,"sampled",7)
        self.assertEqual(len(set(train)),18);self.assertEqual(len(set(val)),24)
        self.assertTrue(callable(predict))
    def test_rejected_predictions_retained(self):
        w=new_world(Random(2),"sin",.02);r=execute10(w,"random",7)
        self.assertIsNotNone(r["der_rmse"])
        self.assertEqual(sum(r[k] for k in ("correct_accept","wrong_accept","correct_reject","wrong_reject")),1)
    def test_abstention_penalties(self):
        self.assertEqual(decision_penalty(0,0),0)
        self.assertEqual(decision_penalty(1,1),0)
        self.assertEqual(decision_penalty(0,1),5000)
        self.assertEqual(decision_penalty(1,0),20000)
    def test_audit_delay_and_freeze(self):
        b=AuditSelector(3);ctx=(1,.02);b.submit(0,ctx,"random",37,True)
        self.assertEqual(b.advance(2,True),0);self.assertEqual(b.advance(3,True),1)
        b=AuditSelector(3,True);b.submit(31,ctx,"random",37,True)
        self.assertEqual(b.advance(34,False),0)
    def test_factorial_stream(self):
        a=tasks11(1100,0);b=tasks11(1100,1)
        self.assertEqual(len(a),80);self.assertEqual(len(b),80)
        self.assertEqual([w.system.vals for _,p,w in a[:32]],[w.system.vals for _,p,w in b[:32]])
        self.assertEqual(sum(p==500 for _,p,w in b[32:]),36)
        self.assertEqual(sum(w.system.sigma==.12 for _,p,w in b[32:]),36)
if __name__=="__main__":unittest.main()
