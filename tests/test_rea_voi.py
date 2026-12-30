import unittest
import numpy as np
from cerebr8.rea_voi import Inference,entropy,choose,library,predict_and_verify
import random
class TestVOI(unittest.TestCase):
    def setUp(self):
        self.table=np.array([[0.]*64,[1.]*64])
    def test_joint_mass_and_update(self):
        m=Inference(self.table,1);m.observe(0,1)
        self.assertAlmostEqual(float(m.W.sum()+m.z.sum()),1)
        self.assertGreater(m.posterior_predict([0])[0][0],.5)
        self.assertGreater(m.q[0,0],.5)
        self.assertEqual(m.q[1,0],.5)
    def test_random_repeat_null(self):
        m=Inference(self.table,1)
        m.observe(2,1);before=m.q[2,1];m.observe(2,0)
        self.assertGreater(before,.5);self.assertAlmostEqual(m.q[2,1],.5)
    def test_information_nonnegative(self):
        m=Inference(self.table,1);s=m.scores([0,1,2],[0,1,2])
        for v in s.values():self.assertTrue(np.all(v>=-1e-9))
        self.assertTrue(np.all(s['diagnostic']<=s['entropy']+1e-9))
        self.assertAlmostEqual(s['brier'][0],s['brier'][1])
    def test_verification_no_update(self):
        m=Inference(self.table,1);m.observe(0,1);w=m.W.copy()
        a=predict_and_verify(m,[1],[0],[2]);b=predict_and_verify(m,[1],[1],[2])
        self.assertEqual(a['probs'],b['probs']);np.testing.assert_array_equal(m.W,w)
    def test_pair_budget(self):
        m=Inference(self.table,1);pool=list(range(32));rng=random.Random(1)
        for i in range(24):
            x=pool[i] if i<4 else choose(m,'random_pairs',pool,0.,rng,i)[0]
            m.observe(x,0)
        self.assertEqual(np.count_nonzero(m.counts),12);self.assertEqual(max(m.counts),2)
    def test_lib_disjoint(self):
        a,p,b=library();self.assertFalse(set(a)&set(b));self.assertEqual(len(b),len(set(b)))
