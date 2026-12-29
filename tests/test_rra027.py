import unittest
import numpy as np

from cerebr8.rra_applicability import choose_route,search,POLICIES,observed


class ApplicabilityToyTests(unittest.TestCase):
    def test_route_fixed_decision(self):
        self.assertEqual(choose_route(True,1.,1.,.9,1.),"memory")
        self.assertEqual(choose_route(True,1.,1.,.99,1.),"scratch")
        self.assertEqual(choose_route(True,1.3,1.,.8,1.),"scratch")
        self.assertEqual(choose_route(False,1.,1.,.1,1.),"scratch")

    def test_budget_and_no_truth_on_unrelated_toy_fixture(self):
        rng=np.random.default_rng(47)
        w={}
        for x,y,n in (("train","ty",48),("sel","sy",30),("route","ry",12),("iid","iy",24),("ch","cy",12)):
            z=rng.uniform(-1,1,(n,2));w[x]=z;w[y]=z[:,0]*z[:,1]
        w["sigma"]=.03
        w["family"]="fake"
        w["f"]=lambda *_: (_ for _ in ()).throw(RuntimeError("hidden truth"))
        inp=observed(w)
        self.assertNotIn("family",inp);self.assertNotIn("f",inp)
        archive=(("sin","x"),("cos","u"))
        for p in POLICIES:
            c,scout,r=search(inp,321,p,() if p=="always_empty" else archive)
            total=(r["paid_labels"]+(0 if p=="always_empty" else 42),
                   r["fits"]+(0 if p=="always_empty" else 32))
            self.assertEqual(total,(126,64))
            self.assertEqual(r["memory_fits"]+r["scratch_fits"],r["fits"])
            if p in ("router","sham_router"):
                self.assertEqual(r["memory_fits"] if r["route"]=="scratch" else r["scratch_fits"],8)
                self.assertEqual(r["chosen_arm"],r["route"])
            if p=="balanced_search":
                self.assertEqual((r["memory_fits"],r["scratch_fits"]),(16,16))

if __name__=="__main__": unittest.main()
