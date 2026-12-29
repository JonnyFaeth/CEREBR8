import unittest
import numpy as np
from cerebr8.rra_aware_verification import base_rows,gate,threshold,metrics
from cerebr8.rra_stable_sparse import law,fit19,support,roll_sim,sensor_base,roll_sensor
from cerebr8.rra_grammar import search,rows20,depth,eval_ast
from sklearn.preprocessing import PolynomialFeatures,StandardScaler

class TestVerifier(unittest.TestCase):
    def test_factorial_and_abstain(self):
        r=list(base_rows(1,"development"))
        self.assertEqual(len(r),96)
        self.assertEqual(r[0]["selected"],r[1]["selected"])
        self.assertEqual(r[0]["challenge"],6)
        self.assertEqual(gate(r[0],"challenge",1.1)["paid_labels"],48)
        self.assertEqual(metrics([gate(x,"abstain",None) for x in r])["risk"],None)
    def test_dev_selection_requires_data(self):
        r=list(base_rows(1,"development"))
        t,e,s=threshold([x for x in r if x["cls"]=="rbf" and x["challenge"]==12])
        self.assertEqual(len(s),13)
        self.assertTrue(t is None or .4<=t<=1.6)
class TestSparse(unittest.TestCase):
    def test_known_support(self):
        rng=np.random.default_rng(4);v=rng.uniform(-2,2,(100,2));P=PolynomialFeatures(3).fit(v/2);X=P.transform(v/2)
        Y=np.array([law("vdp",0,x) for x in v]);c,w=fit19(X,Y,"stlsq")
        self.assertEqual(support("vdp",P,c)[0],1)
        np.testing.assert_allclose(X@c,Y,atol=1e-7)
    def test_rollout_penalty(self):
        path=np.zeros((41,2));P=PolynomialFeatures(3).fit(path)
        c=np.zeros((10,2));c[0]=1e8
        _,r,div,n=roll_sim([path],P,c)
        self.assertEqual(div,n);self.assertTrue(np.isfinite(r))
    def test_sensor_no_future_output(self):
        a=np.arange(150,dtype=float).reshape(50,3)
        x,y=sensor_base(a);self.assertEqual(x.shape,(46,14));self.assertEqual(x[0,0],a[3,2])
        b=a.copy();b[4,2]+=100
        z,_=sensor_base(b);np.testing.assert_allclose(x[0],z[0])
class TestGrammar(unittest.TestCase):
    def test_matched_budget_and_repeat(self):
        rng=np.random.default_rng(4);x=rng.uniform(-1,1,(24,2));y=np.sin(np.pi*x[:,0]*x[:,1])
        for method in ("static","random_grammar","feedback"):
            p,r=search(x,y,x,y,method,5);q,s=search(x,y,x,y,method,5)
            self.assertEqual(r,s);self.assertEqual(r["fits"],32)
            import json
            z=json.loads(r["history"]);self.assertEqual(len({a["expression"] for a in z}),32)
            self.assertTrue(all(a["depth"]<=4 for a in z))
    def test_holdout_not_in_search_signature(self):
        import inspect
        self.assertEqual(list(inspect.signature(search).parameters),["train","ty","selection","sy","policy","seed"])
if __name__=="__main__":unittest.main()
