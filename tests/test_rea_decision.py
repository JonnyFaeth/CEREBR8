import unittest
from cerebr8.rea_decision import evidence_masks,noise_estimate,rank,ensemble,predict,initial_diagnostic,solve
class TestREA033(unittest.TestCase):
    def test_repeat_counts(self):
        self.assertEqual(rank([0,1],[[0,1],[0,0],[1,0]]),[(1,0),(1,1)])
        with self.assertRaises(ValueError): evidence_masks([[0,0]]*3)
    def test_noise_increases(self):
        clean=[[[i,1],[i,1]] for i in range(16)]
        noisy=[[[i,1],[i,0]] for i in range(16)]
        self.assertLess(noise_estimate(clean)[0],noise_estimate(noisy)[0])
    def test_soft_ensemble(self):
        ens,best=ensemble([[(0,1),(3,0)]],.1);self.assertEqual(best,0);self.assertGreater(predict(ens,[0])[0],.99)
    def test_verify_not_fit(self):
        pairs=[[[0,1],[0,1]],[[1,0],[1,0]]];t=[[2,0]]
        a=solve([0,1],[],pairs,t,[[0,1]],[0],.02,False,True)
        b=solve([0,1],[],pairs,t,[[0,0]],[0],.02,False,True)
        self.assertEqual(a['probs'],b['probs']);self.assertEqual(a['candidate_count'],b['candidate_count'])
        self.assertFalse(a['unknown']);self.assertTrue(b['unknown'])
    def test_diag_no_truth(self):
        a=initial_diagnostic([0,1],[[[0,1],[0,1]],[[1,0],[1,0]]],[[2,0]],.02,0)
        self.assertEqual(a['initial_best'],0);self.assertGreaterEqual(a['score'],0)
