import unittest
import numpy as np
from cerebr8.rra_cost_memory import (
    HORIZON,SOURCE_WORLDS,SOURCE_LABELS,SOURCE_FITS,TARGET_FITS,TARGET_LABELS,
    EXTRA_LABELS,EXTRA_FITS,search,budget,query_ids
)

class CostMemoryToyTests(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(SOURCE_WORLDS*SOURCE_LABELS,HORIZON*EXTRA_LABELS)
        self.assertEqual(SOURCE_WORLDS*SOURCE_FITS,HORIZON*EXTRA_FITS)
        self.assertEqual(budget("empty"),(48,30,TARGET_FITS+EXTRA_FITS))
        self.assertEqual(budget("memory"),(24,12,TARGET_FITS))

    def test_fetch_and_budget_on_nonexperimental_fixture(self):
        rng=np.random.default_rng(7)
        w={}
        for x,y,n in (("train","ty",48),("sel","sy",30),("pool","py",96),("iid","iy",24),("ch","cy",12)):
            z=rng.uniform(-1,1,(n,2));w[x]=z;w[y]=z[:,0]*z[:,1]
        w["sigma"]=.03
        archive=(("sin","x"),("cos","u"))
        for mode in ("empty","memory","sham"):
            a=() if mode=="empty" else archive
            c,models,r=search(w,321,a,"disagreement",memory=mode)
            self.assertEqual(r["paid_labels"],TARGET_LABELS+(EXTRA_LABELS if mode=="empty" else 0))
            self.assertEqual(len(models),TARGET_FITS+(EXTRA_FITS if mode=="empty" else 0))
            self.assertEqual(len(set(r["query_selected"].split(";"))),12)
            self.assertEqual(r["retrieval_count"]>0,bool(a))

if __name__=="__main__":unittest.main()
