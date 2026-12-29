import unittest
import numpy as np
from cerebr8.rra_transfer_verifier import basis,rows15,cluster_upper
from cerebr8.rra_temporal import prepare,temporal_rows
from cerebr8.rra_sysid import acquire,sparse_stlsq,poly_lorenz,lorenz,support_f1,fit
from sklearn.preprocessing import PolynomialFeatures

class TransferTest(unittest.TestCase):
    def test_prefix_and_frozen_gate(self):
        rows=rows15(99,"development")
        self.assertEqual(len(rows),384)
        for c in ("trig","hinge"):
            r=[a for a in rows if a["model_class"]==c and a["episode"]==4 and a["policy"]=="challenge" and a["challenge_labels"]==12]
            self.assertEqual(r[0]["chosen"].split(";"),r[1]["chosen"].split(";")[:12])
            self.assertEqual(r[0]["threshold"],1.1)
            self.assertEqual(r[0]["observations"],48)
    def test_cluster(self):
        self.assertEqual(cluster_upper([dict(seed=1,wrong_accept=0,gate=1)]),0)
        self.assertEqual(cluster_upper([dict(seed=1,wrong_accept=1,gate=1)]),1)
class TemporalTest(unittest.TestCase):
    def test_calendar_and_causality(self):
        y={i:float(i%12+i*.03) for i in range(100)}
        r,_=temporal_rows("test",y,0,99)
        z=dict(y);z[85]+=100
        rr,_=temporal_rows("test",z,0,99)
        a=[v for v in r if v["method"]=="rolling"]
        b=[v for v in rr if v["method"]=="rolling"]
        self.assertEqual(a[5]["halfwidth"],b[5]["halfwidth"])
        self.assertEqual(a[5]["pred"],b[5]["pred"])
        self.assertNotEqual(a[6]["halfwidth"],b[6]["halfwidth"])
        del y[30]
        self.assertFalse(any(m in range(30,43) for m,*_ in prepare(y,0,99)))
class SystemIDTest(unittest.TestCase):
    def test_polynomial_and_sparse(self):
        rng=np.random.default_rng(8);x=rng.uniform(-10,10,(100,3))
        X=PolynomialFeatures(2).fit_transform(x/np.array([20,20,30]))
        np.testing.assert_allclose(X,np.array([poly_lorenz(v) for v in x]))
        Y=np.array([lorenz(0,v) for v in x])
        c=sparse_stlsq(X,Y)
        self.assertEqual(support_f1(c),1)
        np.testing.assert_allclose(X@c,Y,atol=1e-8)
        self.assertEqual(len(set(acquire(X,24,1,"active"))),24)
        self.assertEqual(fit(X,Y,"lasso").shape,(10,3))
if __name__=="__main__":unittest.main()
