import unittest,json
import numpy as np
from cerebr8.rra_active_verify import choose_queries,base_rows,gate,choose_threshold
from cerebr8.rra_solver_selection import law,pick,lag,support
from cerebr8.rra_rep_memory import canonical,query_ids,search,subtrees,world,audit,evaluate
from cerebr8.rra_stable_sparse import fit19
from sklearn.preprocessing import PolynomialFeatures
class Verify(unittest.TestCase):
    def test_query_balanced_and_blind(self):
        x=np.arange(96);d=x[::-1]
        for p in ("random","variance","consensus","disagreement"):
            ix=choose_queries(p,x,d,1)
            self.assertEqual(len(set(ix)),12)
            self.assertEqual([sum(i//24==j for i in ix) for j in range(4)],[3]*4)
        self.assertEqual(choose_queries("disagreement",x,d,1)[:3],[0,1,2])
    def test_equal_evidence(self):
        rs=list(base_rows(1,"development"));self.assertEqual(len(rs),192)
        self.assertTrue(all(x["labels"]==54 and x["fits"]==4 for x in rs))
        self.assertEqual(len({x["train_selected"] for x in rs[:4]}),1)
class Solver(unittest.TestCase):
    def test_selection_before_gate(self):
        self.assertEqual(pick([dict(selection_score=.5,method="ridge"),dict(selection_score=.1,method="lasso")]),"lasso")
    def test_known_support_fhn(self):
        r=np.random.default_rng(8);x=r.uniform(-2,2,(200,2));p=PolynomialFeatures(3).fit(x/2);X=p.transform(x/2)
        y=np.array([law("fhn",0,z) for z in x]);c,_=fit19(X,y,"stlsq")
        self.assertEqual(support("fhn",p,c)[0],1)
    def test_no_future_sensor_input(self):
        a=np.arange(100,dtype=float).reshape(50,2);v,_=lag(a);a[2,1]+=100;w,_=lag(a)
        np.testing.assert_array_equal(v[0],w[0])
class Memory(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(canonical(("add","x","u")),canonical(("add","u","x")))
        self.assertEqual(len(subtrees(("tanh",("sin",("add","x","u"))))),3)
    def test_budget_and_query_reveal(self):
        tr,ty,se,sy,pool,py,*_=world(False,1,0,0);asked=[]
        def reveal(i):asked.append(i);return py[i]
        c,h=search(tr,ty,se,sy,pool,reveal,"memory_disagreement",6,(("sin",("add","u","x")),))
        self.assertEqual(len(asked),12);self.assertEqual(len(set(asked)),12);self.assertEqual(h["fits"],32)
        self.assertEqual(len({r["expression"] for r in json.loads(h["history"])}),32)
    def test_source_no_query(self):
        tr,ty,se,sy,pool,py,*_=world(True,2,0,0)
        def reveal(i):raise AssertionError("source query")
        _,h=search(tr,ty,se,sy,pool,reveal,"source",9,source=True)
        self.assertEqual(h["fits"],96)
if __name__=="__main__":unittest.main()
