"""Leakage and deterministic fixture tests only, no real benchmark evaluation."""
import unittest
import numpy as np
from scripts.run_rra_024 import partition, robust_search, run_fold

class TestRRA024(unittest.TestCase):
    def test_partitions(self):
        for fold in range(4):
            I,J,C,K=partition(fold,101)
            self.assertEqual([len(x) for x in (I,J,C,K)],[64,32,32,100])
            self.assertEqual(len(set(np.concatenate([I,J,C,K]))),228)
    def test_robust_repeatability(self):
        r=np.random.default_rng(3)
        A=r.uniform(-1,1,(64,2));B=r.uniform(-1,1,(32,2))
        f=lambda X: np.sin(X[:,0])+X[:,1]**2
        p,a=robust_search(A,f(A),B,f(B),101)
        q,b=robust_search(A,f(A),B,f(B),101)
        self.assertEqual(a,b);self.assertEqual(a["fits_or_programs"],32)
        self.assertTrue(np.array_equal(p(B),q(B)))
    def test_gate_does_not_use_test_truth(self):
        r=np.random.default_rng(7);X=r.uniform(-1,1,(400,2));y=X[:,0]+.2*X[:,1]
        I,J,C,K=partition(0,7)
        a,_=run_fold("fixture","fixture","development",X,y,I,J,C,K,7,methods=("rra_robust",))
        y2=y.copy();y2[K]+=1000
        b,_=run_fold("fixture","fixture","development",X,y2,I,J,C,K,7,methods=("rra_robust",))
        for k in ("accepted","expression","coefficients","calibration_nrmse"):
            self.assertEqual(a[0][k],b[0][k])
        self.assertNotEqual(a[0]["test_nrmse"],b[0]["test_nrmse"])

if __name__=="__main__":unittest.main()
