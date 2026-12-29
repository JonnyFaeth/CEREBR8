import unittest
from random import Random
from cerebr8.rra import Adapter, GRAMMAR, WORLD_MAPS, Observations, candidate, make_world, stream, run_seed, summarize


class TestRRA(unittest.TestCase):
    def test_grammar_unique(self):
        self.assertEqual(len(GRAMMAR), 43)
        self.assertEqual(len(set(GRAMMAR)), 43)
        self.assertTrue(set(WORLD_MAPS) <= set(GRAMMAR))

    def test_split(self):
        w = make_world(Random(2), WORLD_MAPS[-1])
        xs = [set(x for x, _ in pairs) for pairs in
              (w.observations.train, w.observations.validation, w.test)]
        self.assertEqual([len(x) for x in xs], [16, 12, 24])
        self.assertFalse(xs[0] & xs[1] or xs[0] & xs[2] or xs[1] & xs[2])

    def test_candidate_exact(self):
        for rep in WORLD_MAPS:
            w = make_world(Random(9), rep)
            fit, cost = candidate(rep, w.observations)
            self.assertIsNotNone(fit)
            self.assertTrue(all(fit.matches(x, y) for x, y in w.test))
            self.assertEqual(cost, 28*len(rep))

    def test_validation_gate(self):
        data = Observations(((1, 1), (2, 2), (3, 3)), ((4, 900),))
        self.assertIsNone(candidate(("identity",), data)[0])

    def test_adaptation_and_no_learning(self):
        w = make_world(Random(10), ("square", "popcount"))
        a = Adapter()
        fit, n, _, _ = a.solve(w.observations)
        self.assertIsNotNone(fit)
        self.assertGreater(n, 1)
        self.assertEqual(a.order()[0], fit.representation)
        previous = a.scores.copy()
        self.assertEqual(a.solve(w.observations, learn=False)[1], 1)
        self.assertEqual(previous, a.scores)

    def test_frozen_and_exhaustive(self):
        w = make_world(Random(11), ("mod5",))
        f = Adapter("frozen")
        for _ in range(20):
            f.solve(w.observations)
        previous = f.scores.copy()
        f.solve(make_world(Random(12), ("square",)).observations)
        self.assertEqual(previous, f.scores)
        self.assertEqual(Adapter("exhaustive").solve(w.observations)[1], 43)

    def test_random_control_abstains(self):
        w = make_world(Random(0), kind="random_labels")
        self.assertIsNone(Adapter().solve(w.observations)[0])

    def test_reproducible_observations_and_decisions(self):
        self.assertEqual(stream(100, "shift"), stream(100, "shift"))
        a = run_seed(100, "shift")
        b = run_seed(100, "shift")
        def stable(rows):
            return [{k:v for k,v in row.items() if k != "elapsed_s"} for row in rows]
        self.assertEqual(stable(a), stable(b))
        self.assertEqual(summarize(a)["shift"]["adaptive"]["worlds"], 120)


if __name__ == "__main__":
    unittest.main()
