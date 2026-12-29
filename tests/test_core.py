import unittest
from cerebr8.benchmark import benchmark
from cerebr8.palace import MemoryPalace, Memory
from cerebr8.registry import sources,validate_sources
from cerebr8.simulator import make_network, simulate

class TestCerebr8(unittest.TestCase):
    def test_source_catalog(self):
        items=sources()
        self.assertGreaterEqual(len(items),15)
        self.assertTrue(validate_sources(items))
        self.assertTrue(all(s['license_status']=='review_required' for s in items))

    def test_repeatability(self):
        graph=make_network(n=48,seed=5)
        a=simulate(graph,steps=100)
        b=simulate(graph,steps=100)
        self.assertEqual(a,b)

    def test_equivalence(self):
        data=benchmark(n=64,steps=150)
        self.assertTrue(data['equivalent_output'])
        self.assertGreater(data['spikes'],0)

    def test_palace_requires_provenance(self):
        p=MemoryPalace()
        with self.assertRaises(ValueError):p.save(Memory('a','b','x','y',''))
        p.save(Memory('Library','Desk','CUE','A fact','https://example.org'))
        self.assertEqual(p.recall('library','desk').content,'A fact')
        self.assertEqual(len(p.search('fact')),1)

if __name__=='__main__': unittest.main()
