import unittest
from random import Random
from cerebr8.rra_challenge import fit12,make_world12,assess12,apply_gate,qualifies,worlds12
from cerebr8.rra_stopping import config,h13
from cerebr8.rra_external import load_series,partitions,external_fit
class TestRRA1214(unittest.TestCase):
    def test_distinct_families(self):
        dev={w.system.kind for w in worlds12(1200,"development")}
        test={w.system.kind for w in worlds12(1208,"evaluation")}
        self.assertNotIn("rational",dev);self.assertIn("rational",test)
    def test_fixed_vs_variable_budget(self):
        w=make_world12(Random(3),"linear",.02)
        a=assess12(w,"sampled",42)
        b=assess12(w,"sampled",42,24,10.)
        self.assertEqual(a["training"],18);self.assertEqual(b["training"],6)
        self.assertEqual(b["observations"],42)
    def test_challenge_can_veto(self):
        r=dict(iid_score=.7,challenge_score=1.2,ungated_correct=0)
        self.assertEqual(apply_gate(r,"old",1)["gate"],1)
        self.assertEqual(apply_gate(r,"challenge",1)["gate"],0)
    def test_zero_coverage_does_not_pass(self):
        self.assertFalse(qualifies(dict(risk=None,inlib_coverage=0,stress_abstention=1)))
    def test_h13_checks_observation_reduction(self):
        a=dict(risk=.02,inlib_coverage=.8,stress_abstention=.9,correct_accept=.7,mean_observations=48,mean_work=200)
        b=dict(a,mean_observations=54,mean_work=210)
        self.assertTrue(h13(a,b)["pass_gate"])
        self.assertFalse(h13(b,b)["pass_gate"])
    def test_external_data_splits_and_hashes(self):
        for d,ln in (("sunspots",309),("nile",100)):
            yr,y,n,c,budget,ids,mu,sd,coord,pool=partitions(d)
            self.assertEqual(len(y),ln)
            self.assertTrue(max(ids)<n)
            self.assertFalse(set(ids)&{j for i in ids for j in (i-1,i-2)})
            self.assertGreater(len(y),n+c)
if __name__=="__main__":unittest.main()
