import unittest
from random import Random
from cerebr8.rra_active import (make_catalog,make_system,solve,evaluate,INDEX,POOL,
  INITIAL,VALIDATION,HELDOUT,DOMAIN)
class TestRRA4(unittest.TestCase):
    def test_catalog_and_separation(self):
        a=make_catalog(400,True);b=make_catalog(400,False)
        self.assertGreater(len(a.predictions),len(b.predictions))
        self.assertEqual(len(a.predictions),len(set(a.predictions)))
        self.assertFalse(set(POOL)&set(HELDOUT))
        self.assertFalse(set(VALIDATION)&set(HELDOUT))
    def test_active_known(self):
        a=make_catalog(400);s=make_system(Random(1),"macro")
        self.assertIn(s.table,a.predictions)
        r=solve(a,lambda q:s.table[INDEX[q]],"full",12)
        self.assertTrue(r["gate"])
        self.assertEqual(evaluate(a.predictions[r["chosen"]],s),(1,1))
        self.assertLessEqual(r["queries"],7)
    def test_random_gate(self):
        a=make_catalog(400);s=make_system(Random(1),"random")
        self.assertFalse(solve(a,lambda q:s.table[INDEX[q]],"full",12)["gate"])
