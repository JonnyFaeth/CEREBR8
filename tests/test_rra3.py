import unittest
from random import Random
from cerebr8.rra_abstraction import (train_foundation,substitute,expand,MacroSolver,
  make_world,outcome,rows3,FOUNDATION)
from cerebr8.rra_synthesis import X,combine,scalar,size
class TestRRA3(unittest.TestCase):
    def test_parameterized_macro(self):
        f=combine("add",combine("square",X),X)
        arg=combine("div3",X)
        e=expand(("m0",arg),[f])
        self.assertEqual(e,substitute(f,arg))
        self.assertGreater(size(e),size(f))
        self.assertEqual(scalar(e,12),20)
    def test_library_induction(self):
        _,_,macros,rows=train_foundation(300)
        self.assertEqual(len(rows),8)
        self.assertEqual(len(macros),4)
        self.assertTrue(all(r["correct"] for r in rows))
    def test_transfer_and_frozen(self):
        roots,counts,macros,_=train_foundation(301)
        a=MacroSolver("frozen",roots,counts,macros)
        _,_,obs,test=make_world(Random(3),"first","f_of_g")
        fit,tries,ops,calls,_=a.solve(obs)
        self.assertEqual(outcome(fit,test,False)[0],1)
        self.assertGreater(calls,0)
        self.assertEqual(a.macros,macros)
    def test_split_and_negative_gate(self):
        _,_,obs,test=make_world(Random(2),"random","random")
        self.assertFalse(set(x for x,y in obs.train)&set(x for x,y in obs.validation))
        self.assertFalse(set(x for x,y in obs.train+obs.validation)&set(x for x,y in test))
        fit,tries,_,_,_=MacroSolver("plain",[],{},[]).solve(obs)
        self.assertIsNone(fit)
        self.assertLessEqual(tries,2400)
