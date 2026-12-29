import unittest
import numpy as np
from cerebr8.rra_revision_ablation import Archive,Entry,choose,score_feedback,basis,POLICIES,FITS,ACTIVE,RETIRED,INITIAL

class TestRevisionAblation(unittest.TestCase):
    def test_decay_and_context(self):
        e=Entry("x");e.observe("A",0,1,.1);e.observe("B",4,-1,.4)
        self.assertAlmostEqual(e.decay(4,"A"),.5)
        self.assertAlmostEqual(e.decay(4,"B"),-1)
        self.assertAlmostEqual(e.decay(4),-.5)
        for t in range(5,15):e.observe("A",t,1,.1)
        self.assertEqual(len(e.evidence["A"]),4)
    def test_lock_and_budget(self):
        q=np.array([[-.6,.3],[.2,.9],[-.9,-.2],[.7,-.9],[.4,.4],[.1,-.2]])
        y=basis("product_waves",*q.T)
        for p in POLICIES:
            bank=Archive(p);prior=bank.snapshot()
            chosen,models=choose(bank,"A",1,0,(q,y),(q,y),(q,y),(q,y))
            self.assertEqual(prior,bank.snapshot());self.assertEqual(len(models),FITS)
            ev=score_feedback(models,(q,y))
            self.assertEqual(models[chosen]["accepted"],ev[chosen]["accepted"])
            bank.update("A",1,0,ev)
            self.assertEqual(len(bank.active),ACTIVE);self.assertLessEqual(len(bank.retired),RETIRED)
    def test_global_context_invariance_and_restore(self):
        a,b=Archive("global_decay"),Archive("global_decay")
        other="product_waves"
        def ev(bank,best):
            return {n:dict(accepted=n==best,sign=1 if n==best else -1,feedback_rmse=.05 if n==best else .5)
                    for n in set(bank.active)|set(bank.retired)|{best}}
        aa=a.update("A",1,0,ev(a,other));bb=b.update("B",1,0,ev(b,other))
        self.assertEqual(aa,bb);self.assertEqual(list(a.active),list(b.active));self.assertEqual(a.proposals("A",1,1),b.proposals("B",1,1))
        restored=aa["retired"];self.assertIsNotNone(restored)
        evt=a.update("B",1,1,ev(a,restored))
        self.assertEqual(evt["action"],"restore");self.assertEqual(evt["new_version"],2)
        self.assertEqual(len(a.active),ACTIVE);self.assertFalse(set(a.active)&set(a.retired))
if __name__=="__main__":unittest.main()
