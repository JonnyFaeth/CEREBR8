#!/usr/bin/env python3
"""External-p1; original Strogatz ODE benchmark and independent GP comparison."""
import os
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import sys
from time import perf_counter
import warnings

import gplearn
from gplearn.genetic import SymbolicRegressor
import numpy as np
import sklearn
from sklearn.linear_model import Ridge
from sklearn.preprocessing import PolynomialFeatures

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cerebr8.rra_grammar import search

DATA = ROOT / "data/external/srbench_pilot"
TASKS = ("lv1", "vdp1", "glider1", "barmag1")
METHODS = ("rra_static", "rra_random", "rra_feedback", "gplearn32",
           "gplearn2560", "polynomial_ridge")
BASE_SEED = 84021


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest():
    manifest = json.loads((DATA / "manifest.json").read_text())
    for r in manifest["files"]:
        f = ROOT / r["destination"]
        assert r["hash_ok"] and sha256(f) == r["sha256"], f"Source hash mismatch: {f}"
    return manifest


def task_formula(name, points):
    x, y = points.T
    if name == "lv1":
        return 3*x - 2*x*y - x*x
    if name == "vdp1":
        return 10*(y-(x*x*x-x)/3)
    if name == "glider1":
        return -.05*x*x - np.sin(y)
    if name == "barmag1":
        return .5*np.sin(x-y) - np.sin(x)
    raise ValueError(name)


def partition(fold, seed):
    test_idx = np.arange(fold*100, (fold+1)*100)
    pool = np.setdiff1d(np.arange(400), test_idx)
    chosen = np.random.default_rng(seed).permutation(pool)
    return chosen[:64], chosen[64:96], test_idx


def mse(a, b):
    a = np.asarray(a)
    if a.shape != b.shape or not np.all(np.isfinite(a)):
        return float("inf")
    return float(np.mean((a-b)**2))


def fit_method(method, A, z, B, v, seed):
    if method.startswith("rra_"):
        policy = {"rra_static": "static", "rra_random": "random_grammar",
                  "rra_feedback": "feedback"}[method]
        predict, record = search(A, z, B, v, policy, seed)
        return predict, {"expression": record["chosen"], "nodes": record["nodes"],
                         "coefficients": record["coefficient"], "fits_or_programs": record["fits"],
                         "complexity_unit": "proposed candidate nodes; base features+coefficients excluded"}
    if method.startswith("gplearn"):
        population, generations = (32, 1) if method == "gplearn32" else (256, 10)
        model = SymbolicRegressor(population_size=population, generations=generations,
            tournament_size=10, function_set=("add", "sub", "mul", "div", "sin", "cos", "abs", "neg", "sqrt", "log"),
            init_depth=(1,4), const_range=(-2.,2.), metric="mse", parsimony_coefficient=.001,
            random_state=seed, n_jobs=1, stopping_criteria=-1)
        model.fit(A, z)
        candidates = model._programs[-1]
        scored = [(mse(p.execute(B), v), p.length_, str(p), p)
                  for p in candidates if p is not None]
        best = min(scored, key=lambda a: a[:3])
        assert np.isfinite(best[0]), "No finite validation GP program"
        return best[3].execute, {"expression": best[2], "nodes": best[1], "coefficients": None,
            "fits_or_programs": population*len(model.run_details_["generation"]),
            "complexity_unit": "full GP program tokens"}
    if method == "polynomial_ridge":
        options = []
        for degree in range(1,5):
            poly = PolynomialFeatures(degree=degree, include_bias=False)
            F = poly.fit_transform(A)
            model = Ridge(alpha=.05, fit_intercept=True).fit(F,z)
            pred = lambda x, p=poly, m=model: m.predict(p.transform(x))
            options.append((mse(pred(B),v),degree,pred,poly,model))
        _, degree, pred, poly, model = min(options, key=lambda item:item[:2])
        coeff = {name: float(c) for name,c in zip(poly.get_feature_names_out(),model.coef_)}
        coeff["intercept"] = float(model.intercept_)
        return pred, {"expression": f"degree_{degree}", "nodes": len(model.coef_),
            "coefficients": json.dumps(coeff), "fits_or_programs": 4,
            "complexity_unit": "polynomial terms excluding intercept"}
    raise ValueError(method)


def run_fold(name, X, y, fold, seed, formula_ok, *, methods=METHODS):
    I,J,K = partition(fold, seed)
    mu = np.mean(X[I],axis=0)
    sd0 = np.std(X[I],axis=0)
    sd = np.where(sd0 == 0.,1.,sd0)
    ym, ys = float(np.mean(y[I])),float(np.std(y[I]))
    ys = ys if ys != 0. else 1.
    Xn, yn = (X-mu)/sd, (y-ym)/ys
    A,z,B,v = Xn[I],yn[I],Xn[J],yn[J]
    probes = np.random.default_rng(seed+500000).uniform(X[I].min(axis=0), X[I].max(axis=0),(256,2))
    out = []
    for method in methods:
        r = {"task":name,"fold":fold,"seed":seed,"method":method,"n_train":64,"n_validation":32,
             "n_test":100,"status":"ok","error":None,"warning_count":0,"warnings":None,
             "expression":None,"nodes":None,"coefficients":None,"fits_or_programs":None,
             "complexity_unit":None,"elapsed_seconds":None,"validation_nrmse":None,
             "test_rmse":None,"test_nrmse":None,"test_r2":None,"formula_probe_nrmse":None,
             "formula_probe_status":"not_applicable"}
        t0=perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                pred, details = fit_method(method,A,z,B,v,seed)
                r.update(details)
                # elapsed is candidate fitting/selection only; evaluation excluded.
                r["elapsed_seconds"]=perf_counter()-t0
                vm, tm = mse(pred(B), v),mse(pred(Xn[K]),yn[K])
                if not np.isfinite(vm) or not np.isfinite(tm):
                    raise FloatingPointError("Nonfinite selection or test prediction")
                r.update(validation_nrmse=float(np.sqrt(vm)),test_nrmse=float(np.sqrt(tm)),
                         test_rmse=float(np.sqrt(tm)*ys))
                denom=float(np.sum((y[K]-np.mean(y[K]))**2))
                if denom > 0:
                    r["test_r2"]=1.-float(tm*len(K)*ys**2/denom)
                if formula_ok:
                    pm = mse(pred((probes-mu)/sd),(task_formula(name,probes)-ym)/ys)
                    if np.isfinite(pm):
                        r["formula_probe_nrmse"]=float(np.sqrt(pm))
                        r["formula_probe_status"]="ok"
                    else:
                        r["formula_probe_status"]="nonfinite"
                else:
                    r["formula_probe_status"]="suppressed_formula_unverified"
            except Exception as e:
                r["status"]="failed"
                r["error"]=f"{type(e).__name__}: {e}"
                if r["elapsed_seconds"] is None:
                    r["elapsed_seconds"]=perf_counter()-t0
                for key in ("validation_nrmse","test_rmse","test_nrmse","test_r2","formula_probe_nrmse"):
                    r[key]=None
                r["formula_probe_status"]="failed"
            r["warning_count"]=len(caught)
            if caught:
                r["warnings"]=" | ".join(sorted(set(str(w.message) for w in caught)))
        out.append(r)
    return out,{"task":name,"fold":fold,"seed":seed,"train":I.tolist(),"validation":J.tolist(),"test":K.tolist(),
               "input_mean":mu.tolist(),"input_std":sd.tolist(),"label_mean":ym,"label_std":ys}


def finite_summary(rows, field):
    vals=[r[field] for r in rows if r[field] is not None and np.isfinite(r[field])]
    return {"mean":float(np.mean(vals)) if vals else None,
            "median":float(np.median(vals)) if vals else None,"n":len(vals),"total":len(rows)}


def group_summary(rows, fields):
    return {field:finite_summary(rows,field) for field in fields} | {
        "failures":sum(r["status"]!="ok" for r in rows)}


def comparison(rows, comparator):
    selected={(r["task"],r["fold"],r["method"]):r["test_nrmse"] for r in rows}
    pairs=[(selected[(task,fold,"rra_feedback")],selected[(task,fold,comparator)])
           for task in TASKS for fold in range(4)]
    valid=[(a,b) for a,b in pairs if a is not None and b is not None]
    if not valid:
        return {"paired_n":0,"unpaired":len(pairs)}
    a,b=np.asarray(valid).T
    return {"paired_n":len(valid),"unpaired":len(pairs)-len(valid),
            "mean_difference_feedback_minus_other":float(np.mean(a-b)),
            "percent_reduction_relative_to_other":float(100*(1-np.mean(a)/np.mean(b))) if np.mean(b)>0 else None,
            "wins":int(np.sum(a<b)),"ties":int(np.sum(a==b)),"losses":int(np.sum(a>b))}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"experiments/rra_external_pilot")
    parser.add_argument("--smoke",action="store_true",help="artificial fixture only, no external data")
    args=parser.parse_args()
    assert gplearn.__version__=="0.4.3", "Pinned gplearn required"
    assert sklearn.__version__=="1.8.0" and np.__version__=="2.3.5", "Pinned dependencies required"
    if args.smoke:
        rng=np.random.default_rng(100)
        X=rng.uniform(-1,1,(400,2))
        y=X[:,0]**2+.1*X[:,1]
        rows,s=run_fold("artificial_fixture",X,y,0,100,False)
        print(json.dumps([{"method":r["method"],"status":r["status"],"error":r["error"]} for r in rows],indent=2))
        assert all(r["status"]=="ok" for r in rows)
        assert not (set(s["train"])&set(s["validation"]) or set(s["train"])&set(s["test"]) or set(s["validation"])&set(s["test"]))
        return
    manifest=load_manifest()
    rows,splits,checks=[],[],{}
    for i,name in enumerate(TASKS):
        raw=np.genfromtxt(DATA/f"d_{name}.txt",delimiter=",",names=True)
        assert raw.dtype.names==("label","x","y") and len(raw)==400
        X=np.column_stack([raw["x"],raw["y"]])
        y=raw["label"]
        assert np.isfinite(X).all() and np.isfinite(y).all()
        max_err=float(np.max(np.abs(task_formula(name,X)-y)))
        threshold=1e-6*max(1.,float(np.max(np.abs(y))))
        formula_ok=max_err<=threshold
        checks[name]={"max_abs_error":max_err,"tolerance":threshold,"verified_observed_rows":formula_ok}
        for fold in range(4):
            result,info=run_fold(name,X,y,fold,BASE_SEED+100*i+fold,formula_ok)
            rows.extend(result);splits.append(info)
            print(name,fold,[(r["method"],r["test_nrmse"] if r["status"]=="ok" else r["error"]) for r in result],flush=True)
    fields=["test_nrmse","test_rmse","test_r2","validation_nrmse","formula_probe_nrmse","elapsed_seconds","fits_or_programs"]
    result={"protocol":"RRA external-P1","python":platform.python_version(),"platform":platform.platform(),
            "numpy":np.__version__,"scikit_learn":sklearn.__version__,"gplearn":gplearn.__version__,
            "data_manifest_sha256":sha256(DATA/"manifest.json"),
            "protocol_sha256":sha256(ROOT/"docs/rra/consolidation/EXTERNAL_BENCHMARK_PILOT_PROTOCOL.md"),
            "runner_sha256":sha256(Path(__file__).resolve()),
            "formula_consistency":checks,"n_rows":len(rows),
            "overall":{m:group_summary([r for r in rows if r["method"]==m],
                [f for f in fields if f!="test_rmse"]) for m in METHODS},
            "by_task":{name:{m:group_summary([r for r in rows if r["method"]==m and r["task"]==name],fields)
                for m in METHODS} for name in TASKS},
            "feedback_comparisons":{m:comparison(rows,m) for m in METHODS if m!="rra_feedback"},
            "limitations":"Original Strogatz data, not full SRBench; blocked folds correlated, convenience tasks, no independent hold-out trajectory; GP32 matches proposal count only; GP2560 stronger budget; CEREBR8 no memory/gating; no exact symbolic recovery or significance claims."}
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/"runs.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader();writer.writerows(rows)
    (args.output/"splits.json").write_text(json.dumps(splits,indent=2,allow_nan=False)+"\n")
    (args.output/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("Saved",args.output)
    assert len(rows)==96


if __name__=="__main__":
    main()
