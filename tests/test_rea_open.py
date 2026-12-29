import unittest
from cerebr8.rea_open import compose,score,rank_masks,posterior,predictions,verification,admissions
class TestOpenREA(unittest.TestCase):
    def test_composition(self):
        self.assertEqual(compose(5,3,'xor'),6);self.assertEqual(compose(5,3,'and'),1);self.assertEqual(compose(5,3,'or'),7)
    def test_fit_mask_ignores_unobserved_states(self):
        self.assertEqual(score(0b1110,0b0011,0b0010),0)
        self.assertEqual(rank_masks([0b1110,0b0010,0],0b0011,0b0010),[(0,2),(0,14),(1,0)])
    def test_posterior_and_abstain(self):
        e,b=posterior([(0,0),(2,3)],[])
        self.assertEqual(b,0);p=predictions(e,[0,1]);self.assertTrue(all(q<.1 for q in p));self.assertEqual(admissions(p,False),[True,True]);self.assertEqual(admissions(p,True),[False,False])
    def test_validation(self):
        err,l=verification([.01,.99],[0,1]);self.assertEqual(err,0);self.assertLess(l,.02)
        err,l=verification([.01,.99],[1,0]);self.assertEqual(err,2);self.assertGreater(l,4)
