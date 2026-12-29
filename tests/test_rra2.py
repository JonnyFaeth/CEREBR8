import unittest
from random import Random
from cerebr8.rra_synthesis import (X, Synthesizer, combine, enumerate_expr, render, size,
                                  is_new_syntax, VectorWorkspace, scalar)
from cerebr8.rra_benchmark2 import world, stream, NOVEL
from cerebr8.rra import Observations

class TestRRA2(unittest.TestCase):
    def test_lazy_program_generation(self):
        items=list(enumerate_expr(5))
        self.assertEqual(len(items),len(set(items)))
        self.assertTrue(all(size(e)<=5 for e in items))
        self.assertIn(combine("add",combine("square",X),X),items)
        self.assertTrue(is_new_syntax(combine("add",combine("square",X),X)))

    def test_vector_cache_counts_work(self):
        xs=(1,2,3)
        e=combine("add",combine("square",X),X)
        w=VectorWorkspace(xs)
        self.assertEqual(w.vector(e),tuple(scalar(e,x) for x in xs))
        self.assertEqual(w.ops,6)
        w.vector(e)
        self.assertEqual(w.ops,6)

    def test_independent_novel_worlds(self):
        for law in NOVEL:
            _,_,obs,test=world(Random(1),"first_novel",law)
            result=Synthesizer("scratch").solve(obs)
            self.assertIsNotNone(result.fit,law)
            self.assertTrue(all(result.fit.matches(x,y) for x,y in test),law)
            self.assertTrue(is_new_syntax(result.fit.expr),law)

    def test_archive_and_frozen(self):
        _,_,obs,_=world(Random(2),"foundation","square")
        a=Synthesizer()
        fit=a.solve(obs).fit
        self.assertEqual(a.archive[0],fit.expr)
        self.assertEqual(a.solve(obs,learn=False).stage,"archive")
        f=Synthesizer("frozen")
        for _ in range(8):
            f.solve(obs)
        prev=list(f.archive)
        _,_,obs2,_=world(Random(3),"first_novel","square_plus_x")
        f.solve(obs2)
        self.assertEqual(f.archive,prev)

    def test_budget_gate_and_split(self):
        obs=Observations(((1,1),(2,4)),((3,9),))
        self.assertIsNone(Synthesizer(max_trials=1).solve(obs).fit)
        phase,law,o,test=stream(200)[8]
        train={x for x,_ in o.train}; val={x for x,_ in o.validation}; te={x for x,_ in test}
        self.assertEqual((len(train),len(val),len(te)),(16,12,24))
        self.assertFalse(train&val or train&te or val&te)
        self.assertEqual(stream(200),stream(200))

    def test_invalid_labels_abstain(self):
        _,_,obs,_=world(Random(0),"random","random")
        self.assertIsNone(Synthesizer().solve(obs).fit)

if __name__=="__main__":
    unittest.main()
