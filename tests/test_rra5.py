import unittest
from cerebr8.rra_meta import Selector,ACTIONS,tasks,rows5
class TestRRA5(unittest.TestCase):
    def test_selector_context_and_freeze(self):
        s=Selector(True)
        for i,a in enumerate(ACTIONS):
            self.assertEqual(s.choose(1,True),a)
            s.update(1,a,i+1,True)
        self.assertEqual(s.choose(1,False),"random")
        before=s.snapshot()
        s.update(1,"random",9999,False)
        self.assertEqual(s.snapshot(),before)
        self.assertEqual(s.choose(2000,True),"random")
    def test_shift_and_calibration(self):
        q=tasks(500)
        self.assertEqual(len(q),72)
        self.assertEqual(sum(c==1 for ph,c,_ in q if ph=="calibration"),12)
        self.assertEqual(sum(c==1 for ph,c,_ in q if ph=="evaluation"),36)
        self.assertEqual(sum(s.kind=="macro" for ph,_,s in q if ph=="evaluation"),36)
    def test_accounting(self):
        rows,_=rows5(500)
        self.assertEqual(len(rows),360)
        for r in rows:
            self.assertEqual(r["actual_cost"],r["ops"]+r["context_cost"]*r["queries"])
            self.assertEqual(r["validation_loss"],r["actual_cost"]+10000*(not r["gate"]))
            if r["policy"]=="frozen" and r["phase"]=="evaluation":
                self.assertEqual(r["estimates_before"],r["estimates_after"])
