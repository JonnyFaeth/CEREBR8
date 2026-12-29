"""Artificial unit fixtures: no frozen experiment stream generation."""
import unittest
import numpy as np
from cerebr8.rra_revision import Archive, POLICIES, fit, predict, basis, scoring, feedback_evidence

class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.q=np.array([[-.8,.9],[.2,.8],[-.4,-.2],[.6,-.8],[.1,.7],[.5,.1]])
    def test_budget_and_no_mutation_before_feedback(self):
        y=basis("cos_nested",*self.q.T)
        for p in POLICIES:
            a=Archive(p); before=a.snapshot()
            n,models=scoring(a,"A",(self.q,y),(self.q,y),(self.q,y),(self.q,y),1,0)
            self.assertEqual(before,a.snapshot())
            self.assertEqual(len(models),6)
            self.assertIn(n,models)
            ev=feedback_evidence(models,(self.q,y))
            self.assertEqual(len(ev),6)
    def test_reversible_restore_and_capacity(self):
        a=Archive("reversible")
        def evidence(good, candidates):
            return {n:dict(sign=(1 if n==good else -1),feedback_rmse=(.05 if n==good else .8),accepted=n==good) for n in candidates}
        ev=evidence("cos_nested",list(a.active)+["cos_nested","cube_u","sin_x"])
        e=a.update("A",0,1,ev)
        self.assertEqual(e["action"],"replace")
        old=e["retired"]
        ev=evidence(old,list(a.active)+[old,"cube_u","sin_x"])
        e=a.update("A",1,1,ev)
        self.assertTrue(e["rollback"])
        self.assertEqual(e["new_version"],2)
        self.assertEqual(len(a.active),3)
        self.assertLessEqual(len(a.history),3)
        self.assertFalse(set(a.active)&set(a.history))
    def test_frozen_no_replace(self):
        a=Archive("frozen")
        ev={n:dict(sign=1 if n=="sin_x" else -1,feedback_rmse=.01 if n=="sin_x" else 1.,accepted=n=="sin_x") for n in list(a.active)+["sin_x","sin_diff","cube_u"]}
        before=set(a.active)
        self.assertEqual(a.update("A",0,1,ev)["action"],"none")
        self.assertEqual(set(a.active),before)

if __name__=="__main__": unittest.main()
