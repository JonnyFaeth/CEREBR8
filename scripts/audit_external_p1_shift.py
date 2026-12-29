"""Retrospective description of external-P1 split support, not an evaluation or tuner."""
import argparse
import csv
import json
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial import Delaunay
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/rra_external_pilot"
DATA = ROOT / "data/external/srbench_pilot"
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT/"experiments/rra_consolidation/external_p1_shift_audit.json")
    args = parser.parse_args()
    splits = json.loads((BASE/"splits.json").read_text())
    groups = defaultdict(list)
    for row in csv.DictReader((BASE/"runs.csv").open()):
        groups[row["task"], int(row["fold"])].append(row)
    records = []
    for split in splits:
        task, fold = split["task"], split["fold"]
        d = np.genfromtxt(DATA/f"d_{task}.txt", delimiter=",", names=True)
        x = np.column_stack((d["x"], d["y"]))
        y = d["label"]
        tr = np.array(split["train"]); va = np.array(split["validation"]); te = np.array(split["test"])
        assert len(set(tr)&set(va)) == len(set(tr)&set(te)) == len(set(va)&set(te)) == 0
        p = (x - x[tr].mean(axis=0)) / np.where(x[tr].std(axis=0)>0,x[tr].std(axis=0),1)
        hull = Delaunay(p[tr])
        def geometry(a):
            return dict(outside_train_box=int(np.sum(np.any((p[a]<p[tr].min(axis=0))|(p[a]>p[tr].max(axis=0)),axis=1))),
                        outside_train_convex_hull=int(np.sum(hull.find_simplex(p[a])<0)),
                        nearest_train_distance_median=float(np.median(np.min(np.linalg.norm(p[a,None,:]-p[None,tr,:],axis=2),axis=1))),
                        nearest_train_distance_max=float(np.max(np.min(np.linalg.norm(p[a,None,:]-p[None,tr,:],axis=2),axis=1))))
        rows=groups[task,fold]
        err={r["method"]:dict(validation_nrmse=float(r["validation_nrmse"]),test_nrmse=float(r["test_nrmse"]),test_rmse=float(r["test_rmse"])) for r in rows}
        val_chosen=min(err,key=lambda m:err[m]["validation_nrmse"])
        test_best=min(err,key=lambda m:err[m]["test_nrmse"])
        records.append(dict(task=task,fold=fold,train_std=float(y[tr].std()),test_std=float(y[te].std()),
                            validation_geometry=geometry(va),test_geometry=geometry(te),
                            validation_chosen=val_chosen,test_best=test_best,
                            best_validation_regret=float(err[val_chosen]["test_nrmse"]-err[test_best]["test_nrmse"]),
                            methods=err))
    fb=np.array([r["methods"]["rra_feedback"]["test_nrmse"] for r in records])
    o=np.array([r["test_geometry"]["nearest_train_distance_max"] for r in records])
    k=int(np.argmax(fb))
    result=dict(status="retrospective descriptive only; not tuning or prospective test",
                records=records, n_folds=len(records),
                validation_chosen_equals_test_best=sum(r["validation_chosen"]==r["test_best"] for r in records),
                max_feedback_fold_fraction_of_total_error_sum=float(fb[k]/fb.sum()),
                max_feedback_fold=[records[k]["task"], records[k]["fold"]],
                spearman_feedback_error_vs_max_standardized_nearest_distance=float(spearmanr(fb,o).statistic),
                caveats="Public deterministic data; overlapping partitions and correlated trajectory rows; 16 folds not independent tasks. Geometry excludes labels, no new fits or method reevaluation; posthoc correlations are not causal or inferential.")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="records"},indent=2))
    print(json.dumps(records[k],indent=2))
if __name__ == "__main__":
    main()
