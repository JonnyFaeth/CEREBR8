import random
import unittest
from cerebr8.rea import (BinaryBasis,Work,RepresentationLearner,VersionSpace,feature,dimension,
                         candidate_library,candidate_columns,fit_support)

class TestREA(unittest.TestCase):
    def test_echelon_solution_and_identifiability(self):
        b=BinaryBasis(3,Work());b.insert(0b101,1);b.insert(0b011,0)
        x=b.solution();self.assertEqual((x&5).bit_count()%2,1);self.assertEqual((x&3).bit_count()%2,0)
        self.assertTrue(b.contains(0b110));self.assertFalse(b.contains(1));b.insert(6,0);self.assertTrue(b.inconsistent)
    def test_learned_projection_preserves_quadratic(self):
        xs=[0,0b101,0b110,0b011];y=[0,1,0,1]
        a=RepresentationLearner('adaptive',3,xs,random.Random(1));a.fit(list(zip(xs,y)))
        self.assertEqual(len(a.coords),2);self.assertEqual([a.predict(x) for x in xs],list(zip(y,[True]*4)))
        self.assertFalse(a.predict(0b100)[1]);self.assertGreater(a.work.total(),0)
    def test_unsupported_and_contradiction(self):
        a=RepresentationLearner('raw',3,[0,1],random.Random(1));a.fit([(0,0)])
        self.assertEqual(a.predict(0),(0,True));self.assertFalse(a.predict(1)[1])
        b=RepresentationLearner('raw',3,[0,1],random.Random(1));b.fit([(0,0),(0,1)]);self.assertFalse(b.predict(0)[1])
    def test_feature_size(self):
        for n in range(1,10): self.assertEqual(feature((1<<n)-1,list(range(n)),Work()).bit_count(),dimension(n))
    def test_query_balance(self):
        # x0 splits 3:1, x1 splits 2:2, x2 no split.
        s=VersionSpace([1,3,0],4);x,score=s.choose('balance',[0,1,2],[],random.Random(1))
        self.assertEqual((x,score),(1,2));s.observe(1,1);self.assertEqual(s.alive,3);self.assertEqual(s.predict(1),(1,True));self.assertFalse(s.predict(0)[1])
    def test_query_empty(self):
        s=VersionSpace([0,3],2);s.observe(0,1);self.assertFalse(s.alive);self.assertFalse(s.predict(1)[1]);self.assertEqual(s.choose('balance',[1],[0],random.Random(2))[0],1)
    def test_library_small(self):
        lib=candidate_library(3);self.assertEqual(len({m for _,m in lib}),len(lib))
        cols=candidate_columns(lib,3)
        for x in range(8):
            for i,(_,m) in enumerate(lib):self.assertEqual((cols[x]>>i)&1,(m>>x)&1)
    def test_basis_projection_injective(self):
        xs=[0,3,12,15];b=fit_support(xs,4,Work());coords=sorted(b.rows)
        self.assertEqual(len({tuple(x>>i&1 for i in coords) for x in xs}),len(xs))
