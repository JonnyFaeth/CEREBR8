#!/usr/bin/env python3
"""RRA-024: external extrapolation and reliability study. See frozen protocol."""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import argparse
import csv
import hashlib
import json
from pathlib import Path
from random import Random
from time import perf_counter, process_time
import platform
import sys
import warnings
import numpy as np
import sklearn
import gplearn
from sklearn.kernel_ridge import KernelRidge

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from cerebr8.rra_grammar import search, mutate, random_ast, depth, nodes, expr, featurize
from scripts.run_external_srbench_pilot import fit_method

DEV=("lv1","vdp1","glider1","barmag1")
EVAL=("bacres1","bacres2","predprey1","predprey2","shearflow1","shearflow2")
METHODS=("rra_static","rra_random","rra_feedback","rra_robust","gplearn32","gplearn2560","polynomial_ridge","kernel_ridge")
PROTOCOL=ROOT/"docs/rra/PROTOCOL_024.md"
MANIFEST=ROOT/"data/external/rra024/manifest.json"
FAIL_PENALTY=1e6

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_sources():
    manifest=json.loads(MANIFEST.read_text())
    for f in manifest["files"]:
        assert sha256(ROOT/f["path"])==f["sha256"],f"Snapshot modified: {f['path']}"
    return manifest

def partition(fold,seed):
    K=np.arange(fold*100,(fold+1)*100)
    pool=np.setdiff1d(np.arange(400),K)
    I=np.random.default_rng(seed).permutation(pool)
    return I[:64],I[64:96],I[96:128],K

def rmse(p,y):
    p=np.asarray(p)
    if p.shape!=y.shape or not np.isfinite(p).all():
        return FAIL_PENALTY
    with np.errstate(over="ignore",invalid="ignore"):
        result=float(np.sqrt(np.mean((p-y)**2)))
    return result if np.isfinite(result) else FAIL_PENALTY

def distance(X,train):
    return np.sqrt(np.min(np.sum((X[:,None,:]-train[None,:,:])**2,axis=2),axis=1))

def robust_search(A,z,B,v,seed):
    rng=Random(seed)
    far=np.argsort(distance(B,A),kind="stable")[len(B)//2:]
    # Unlabeled probes are a Cartesian box determined solely from training geometry.
    lo,hi=A.min(axis=0),A.max(axis=0)
    extent=hi-lo
    q=np.array([[x,y] for x in np.linspace(lo[0]-.25*extent[0],hi[0]+.25*extent[0],7)
                      for y in np.linspace(lo[1]-.25*extent[1],hi[1]+.25*extent[1],7)])
    seen=set();best=None
    for i in range(32):
        if i%8==0: parent=best[1] if best is not None else None
        while True:
            t=mutate(rng,parent) if i>=8 and rng.random()<.8 else random_ast(rng,rng.choice((1,2,3,4)))
            s=expr(t)
            if s not in seen and 0<depth(t)<=4:break
        seen.add(s)
        X=featurize(A,t)
        c=np.linalg.solve(X.T@X+.05*np.eye(5),X.T@z)
        vp=featurize(B,t)@c
        gp=featurize(q,t)@c
        near_m=rmse(vp,v);far_m=rmse(vp[far],v[far])
        # Penalize unsupported growth in prediction amplitude, NOT oracle target error.
        with np.errstate(over="ignore",invalid="ignore"):
            growth=float(np.sqrt(np.mean(np.maximum(np.abs(gp)-4.,0.)**2)))
        if not np.isfinite(growth):growth=FAIL_PENALTY
        order=(max(near_m,far_m)+.10*near_m+.05*growth,nodes(t),s)
        if best is None or order<best[0]:best=(order,t,c,near_m,far_m,growth)
    order,t,c,m,f,g=best
    return lambda X:featurize(X,t)@c,dict(expression=expr(t),nodes=nodes(t),
         coefficients=";".join(map(str,c)),fits_or_programs=32,
         complexity_unit="proposed AST nodes; base terms excluded",robust_score=order[0],
         robust_far_nrmse=f,robust_growth=g)

def candidate(method,A,z,B,v,seed):
    if method=="rra_robust":return robust_search(A,z,B,v,seed)
    if method=="kernel_ridge":
        options=[]
        for alpha in (.05,.5):
            for gamma in (.1,1.):
                fit=KernelRidge(alpha=alpha,gamma=gamma,kernel="rbf").fit(A,z)
                options.append((rmse(fit.predict(B),v),alpha,gamma,fit))
        _,alpha,gamma,fit=min(options,key=lambda a:a[:3])
        return fit.predict,dict(expression=f"rbf_kernel_alpha={alpha}_gamma={gamma}",nodes=None,
                  coefficients=None,fits_or_programs=4,complexity_unit="kernel regressor, not symbolic")
    return fit_method(method,A,z,B,v,seed)

def run_fold(task,family,stage,X,y,I,J,C,K,seed,*,X_test=None,y_test=None,methods=METHODS):
    # Distinct identification recording in buck: K indexes X_test, y_test.
    assert not (set(I)&set(J) or set(I)&set(C) or set(J)&set(C))
    if X_test is None:
        X_test,y_test=X,y
        assert not set(K)&(set(I)|set(J)|set(C))
    mu,sd=X[I].mean(axis=0),X[I].std(axis=0)
    sd=np.where(sd==0,1.,sd)
    ym,ys=float(y[I].mean()),float(y[I].std());ys=ys or 1.
    A,B,D,T=(X[I]-mu)/sd,(X[J]-mu)/sd,(X[C]-mu)/sd,(X_test[K]-mu)/sd
    z,v,w,t=(y[I]-ym)/ys,(y[J]-ym)/ys,(y[C]-ym)/ys,(y_test[K]-ym)/ys
    cq=float(np.quantile(distance(D,A),.9));tq=float(np.quantile(distance(T,A),.9))
    support_ok=tq<=2*max(cq,1e-8)
    rows=[]
    for method in methods:
        row=dict(stage=stage,family=family,task=task,seed=seed,method=method,
                 n_train=len(I),n_selection=len(J),n_calibration=len(C),n_test=len(K),
                 selection_nrmse=None,calibration_nrmse=None,test_nrmse=FAIL_PENALTY,physical_test_rmse=None,
                 calibration_distance_q90=cq,test_distance_q90=tq,support_ok=bool(support_ok),
                 accepted=False,bad=True,catastrophic=True,status="failed",error=None,warning_count=0,
                 warnings=None,expression=None,nodes=None,coefficients=None,complexity_unit=None,
                 fits_or_programs=None,robust_score=None,robust_far_nrmse=None,robust_growth=None,
                 elapsed_s=None,cpu_s=None)
        t0,c0=perf_counter(),process_time()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                if method=="persistence":
                    # Buck features: [input at t, observed y at t]; response y at t+1.
                    pred=lambda q:(q[:,1]*sd[1]+mu[1]-ym)/ys
                    details=dict(expression="previous_observed_output",fits_or_programs=0,
                                 complexity_unit="no fitted model")
                else: pred,details=candidate(method,A,z,B,v,seed)
                row.update(details)
                # Freeze gate before scoring test labels (batch features available).
                ps,pc,pt=pred(B),pred(D),pred(T)
                if any(not np.isfinite(x).all() for x in (ps,pc,pt)):
                    raise FloatingPointError("nonfinite prediction")
                sel=rmse(ps,v);cal=rmse(pc,w)
                accept=bool(cal<=.5 and support_ok)
                test=rmse(pt,t)
                row.update(selection_nrmse=sel,calibration_nrmse=cal,test_nrmse=test,
                           physical_test_rmse=test*ys,accepted=accept,bad=test>.5,
                           catastrophic=test>2,status="ok")
            except Exception as e:row["error"]=f"{type(e).__name__}: {e}"
            row["warning_count"]=len(caught)
            row["warnings"]=" | ".join(sorted({str(w.message) for w in caught})) or None
        row["elapsed_s"]=perf_counter()-t0;row["cpu_s"]=process_time()-c0
        rows.append(row)
    return rows,dict(task=task,stage=stage,seed=seed,train=I.tolist(),selection=J.tolist(),
                     calibration=C.tolist(),test=K.tolist(),test_record="validation" if stage=="measured" else "same_record",
                     train_mu=mu.tolist(),train_std=sd.tolist(),label_mean=ym,label_std=ys)

def task_family(task):
    return task.rstrip("12")

def choose_comparator(rows):
    dev=[r for r in rows if r["stage"]=="development"]
    def loss(m):
        rr=[r for r in dev if r["method"]==m]
        return float(np.mean([np.mean([r["test_nrmse"] for r in rr if r["family"]==f]) for f in sorted({r["family"] for r in rr})]))
    return min([m for m in METHODS if m!="rra_robust"],key=lambda m:(loss(m),m))

def summarize(rows,strongest):
    out={}
    for stage in ("development","heldout","measured"):
        rr=[r for r in rows if r["stage"]==stage]
        methods=list(dict.fromkeys(r["method"] for r in rr))
        stage_summary={}
        for m in methods:
            r=[a for a in rr if a["method"]==m];v=np.array([a["test_nrmse"] for a in r])
            fam={f:float(np.mean([a["test_nrmse"] for a in r if a["family"]==f])) for f in sorted({a["family"] for a in r})}
            acc=[a for a in r if a["accepted"]];bad=sum(a["bad"] for a in acc)
            hard=[a for a in r if a["catastrophic"]]
            stage_summary[m]={"n":len(r),"mean_nrmse":float(np.mean(list(fam.values()))),
                "median_nrmse":float(np.median(v)),"max_nrmse":float(v.max()),"family_mean_nrmse":fam,
                "catastrophic":len(hard),"accepted":len(acc),"bad_accepted":bad,
                "accepted_risk":bad/len(acc) if acc else None,"coverage":len(acc)/len(r),
                "catastrophic_rejection":sum(not a["accepted"] for a in hard)/len(hard) if hard else None,
                "failures":sum(a["status"]!="ok" for a in r),"warnings":sum(a["warning_count"] for a in r),
                "mean_elapsed_s":float(np.mean([a["elapsed_s"] for a in r])),
                "mean_cpu_s":float(np.mean([a["cpu_s"] for a in r]))}
        out[stage]=stage_summary
    # Comparator was locked before any heldout fit; assert from dev rows.
    assert strongest==choose_comparator(rows)
    h=out["heldout"];p=h["rra_robust"];q=h[strongest];f=h["rra_feedback"]
    tests={
        "primary_10pct_gain_vs_development_best":p["mean_nrmse"]<=.9*q["mean_nrmse"],
        "10pct_gain_vs_feedback":p["mean_nrmse"]<=.9*f["mean_nrmse"],
        "no_family_degradation_over_10pct":all(v<=1.1*q["family_mean_nrmse"][k] for k,v in p["family_mean_nrmse"].items()),
        "fewer_or_equal_catastrophic_than_best":p["catastrophic"]<=q["catastrophic"],
        "risk_le_5pct":p["accepted_risk"] is not None and p["accepted_risk"]<=.05,
        "coverage_ge_70pct":p["coverage"]>=.7,
        "no_catastrophic_acceptance":not any(r["accepted"] and r["catastrophic"] for r in rows if r["stage"]=="heldout" and r["method"]=="rra_robust"),
        "zero_failures":p["failures"]==0,
    }
    return out,strongest,tests

def save(output,rows,splits,manifest,strongest):
    output.mkdir(parents=True,exist_ok=True)
    with (output/"runs.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    (output/"splits.json").write_text(json.dumps(splits,indent=1,allow_nan=False)+"\n")
    summary,strongest,criteria=summarize(rows,strongest)
    ob={"protocol":"RRA-024","n_rows":len(rows),"source_manifest_sha256":sha256(MANIFEST),
        "protocol_sha256":sha256(PROTOCOL),"runner_sha256":sha256(Path(__file__).resolve()),
        "python":platform.python_version(),"numpy":np.__version__,"sklearn":sklearn.__version__,"gplearn":gplearn.__version__,
        "development_selected_comparator":strongest,"criteria":criteria,"joint_pass":all(criteria.values()),"stages":summary}
    (output/"summary.json").write_text(json.dumps(ob,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"comparator":strongest,"criteria":criteria,"joint_pass":all(criteria.values())},indent=2),flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"experiments/rra/rra024")
    parser.add_argument("--smoke",action="store_true")
    args=parser.parse_args()
    assert (np.__version__,sklearn.__version__,gplearn.__version__)==("2.3.5","1.8.0","0.4.3")
    if args.smoke:
        rng=np.random.default_rng(101)
        X=rng.uniform(-1,1,(400,2));y=.3*X[:,0]**2+np.sin(X[:,1])
        I,J,C,K=partition(0,101)
        r,s=run_fold("artificial","artificial","development",X,y,I,J,C,K,101)
        print([(a["method"],a["status"],a["error"]) for a in r])
        assert all(a["status"]=="ok" for a in r)
        return
    manifest=verify_sources()
    rows=[];splits=[]
    strongest=None
    for i,task in enumerate(DEV+EVAL):
        if i==len(DEV):
            strongest=choose_comparator(rows)
            print("Locked development comparator:",strongest,flush=True)
        stage="development" if task in DEV else "heldout"
        directory="srbench_pilot" if stage=="development" else "rra024"
        raw=np.genfromtxt(ROOT/f"data/external/{directory}/d_{task}.txt",delimiter=",",names=True)
        assert len(raw)==400 and raw.dtype.names==("label","x","y")
        X=np.column_stack((raw["x"],raw["y"]));y=raw["label"]
        assert np.isfinite(X).all() and np.isfinite(y).all()
        for fold in range(4):
            seed=240000+i*100+fold
            I,J,C,K=partition(fold,seed)
            r,s=run_fold(task,task_family(task),stage,X,y,I,J,C,K,seed)
            rows.extend(r);s["fold"]=fold;splits.append(s)
            print(stage,task,fold,flush=True)
    def buck_dataset(filename):
        d=np.genfromtxt(ROOT/f"data/external/buck/{filename}",delimiter=",",names=True)
        return np.column_stack((d["input"][:-1],d["y"][:-1])),d["y"][1:]
    X,y=buck_dataset("buck_id.csv");XT,yT=buck_dataset("buck_valid.csv")
    for fold in range(4):
        seed=249000+fold
        idx=np.random.default_rng(seed).permutation(len(X))
        I,J,C=idx[:64],idx[64:96],idx[96:128]
        K=np.arange(fold*200,(fold+1)*200)
        r,s=run_fold("buck","buck","measured",X,y,I,J,C,K,seed,X_test=XT,y_test=yT,
                     methods=METHODS+("persistence",))
        rows.extend(r);s["fold"]=fold;splits.append(s)
        print("measured","buck",fold,flush=True)
    assert len(rows)==356
    save(args.output,rows,splits,manifest,strongest)

if __name__=="__main__":main()
