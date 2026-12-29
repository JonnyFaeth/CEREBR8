import unittest
import numpy as np
from scripts.run_rra_028 import fold_run, partition, select, nearest

class TestAcquisition028(unittest.TestCase):
    def test_partition_and_label_count(self):
        X=np.random.default_rng(11).uniform(-1,1,(400,2))
        for f in range(4):
            I,S,C,P,T=partition(X,f,19)
            self.assertEqual([len(r) for r in (I,S,C,P,T)],[32,32,32,204,100])
            self.assertEqual(len(set(np.concatenate((I,S,C,P,T)))),400)
            col=f//2
            if f%2:self.assertGreaterEqual(X[T,col].min(), X[P,col].max())
            else:self.assertLessEqual(X[T,col].max(),X[P,col].min())

    def test_target_vs_spacefill_toy(self):
        initial=np.array([[0.],[.1]])
        pool=np.array([[-10.],[1.],[2.],[3.]])
        target=np.array([[4.],[5.]])
        a,p,c=select("target",initial,pool,target,1,k=1)
        b,_,_=select("spacefill",initial,pool,target,1,k=1)
        self.assertEqual(a.tolist(),[3])
        self.assertEqual(b.tolist(),[0])
        self.assertLess(nearest(target,np.vstack((initial,pool[a]))).max(),nearest(target,np.vstack((initial,pool[b]))).max())
        self.assertGreater(p,0);self.assertGreater(c,0)

    def test_target_labels_do_not_change_predictions_or_decision(self):
        rng=np.random.default_rng(16)
        X=rng.uniform(-1,1,(400,2));y=X[:,0]**2+.1*X[:,1]
        I,S,C,P,T=partition(X,3,117)
        a,sa=fold_run("toy","development",3,117,X,y,I,S,C,P,T)
        y2=y.copy();y2[T]+=200
        b,sb=fold_run("toy","development",3,117,X,y2,I,S,C,P,T)
        self.assertEqual(sa,sb)
        for x,z in zip(a,b):
            self.assertEqual(x["expression"],z["expression"])
            self.assertEqual(x["gate_score"],z["gate_score"])
            self.assertEqual(x["accepted"],z["accepted"])
            self.assertNotEqual(x["ungated_nrmse"],z["ungated_nrmse"])
            self.assertEqual(x["paid_labels"],128)
            self.assertTrue(x["support_ok"]<=x["possible_support"])

if __name__=="__main__":unittest.main()
