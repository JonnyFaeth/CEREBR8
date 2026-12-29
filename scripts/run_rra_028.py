#!/usr/bin/env python3
"""RRA-028: coverage-seeking offline covariate-only querying. See frozen protocol."""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import argparse, csv, hashlib, json, platform, sys, warnings
from pathlib import Path
from time import perf_counter, process_time
import numpy as np
import sklearn,gplearn
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
from sklearn.preprocessing import PolynomialFeatures

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_rra_024 import robust_search

PROTOCOL=ROOT/"docs/rra/PROTOCOL_028.md"
MANIFEST=ROOT/"data/external/rra028/manifest.json"
DEV=("lv1","vdp1","glider1","barmag1","bacres1","bacres2","predprey1","predprey2","shearflow1","shearflow2")
EVAL=("lv2","vdp2","glider2","barmag2")
POLICIES=("random","spacefill","target")
MODELS=("kernel","polynomial","robust_rra")
QUERY=32
FAIL=1e6

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_sources():
    for f in json.loads(MANIFEST.read_text())["files"]:
        p=ROOT/f["path"]
        data=p.read_bytes()
        assert hashlib.sha256(data).hexdigest()==f["sha256"],str(p)
        assert hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()==f["blob_sha1"],str(p)

def d2(A,B):
    return np.sum((A[:,None,:]-B[None,:,:])**2,axis=2)

def nearest(A,B):
    return np.sqrt(np.min(d2(A,B),axis=1))

def partition(X,fold,seed):
    # A geometric extreme quartile on one coordinate is held out in its entirety.
    assert len(X)==400 and X.shape[1]==2
    idx=np.argsort(X[:,fold//2],kind="stable")
    T=idx[:100] if fold%2==0 else idx[-100:]
    eligible=np.setdiff1d(np.arange(len(X)),T)
    p=np.random.default_rng(seed).permutation(eligible)
    return p[:32],p[32:64],p[64:96],np.sort(p[96:]),np.sort(T)

def select(policy,initial,pool,target,seed,k=QUERY):
    """Only covariates; returns pool-row offsets and operation counts."""
    assert len(pool)>=k and len(initial)>0 and len(target)>0
    if policy=="random":
        return np.random.default_rng(seed).choice(len(pool),size=k,replace=False),0,0
    picked=[]; valid=np.ones(len(pool),dtype=bool)
    if policy=="spacefill":
        ds=d2(pool,initial).min(axis=1);pairs=len(pool)*len(initial); cells=0
        for _ in range(k):
            j=int(np.argmax(np.where(valid,ds,-np.inf)));valid[j]=False;picked.append(j)
            ds=np.minimum(ds,d2(pool,pool[j:j+1])[:,0]);pairs+=len(pool);cells+=len(pool)
    elif policy=="target":
        # Greedy reduction of average squared nearest labelled distance to target features.
        # All candidates remain in allowed pool, never in held-out target.
        ds=d2(target,initial).min(axis=1)
        cand=d2(pool,target);pairs=len(target)*(len(initial)+len(pool));cells=0
        for _ in range(k):
            improvement=np.maximum(ds[None,:]-cand,0).sum(axis=1)
            # Tie by eligible row order (pool sorted by source row ID).
            j=int(np.argmax(np.where(valid,improvement,-np.inf)));valid[j]=False;picked.append(j)
            ds=np.minimum(ds,cand[j]);cells+=len(pool)*len(target)
    else: raise ValueError(policy)
    return np.asarray(picked),pairs,cells

def rmse(p,y):
    p=np.asarray(p)
    if p.shape!=y.shape or not np.isfinite(p).all(): raise FloatingPointError("nonfinite or shape mismatch")
    with np.errstate(over="ignore",invalid="ignore"):
        z=float(np.sqrt(np.mean((p-y)**2)))
    if not np.isfinite(z):raise FloatingPointError("overflow")
    return z

def fit_model(model,A,z,B,v,seed):
    if model=="robust_rra":
        pred,desc=robust_search(A,z,B,v,seed)
        return pred,desc["expression"],32
    opts=[]
    if model=="kernel":
        for alpha in (.05,.5):
            for gamma in (.1,1.):
                m=KernelRidge(alpha=alpha,gamma=gamma,kernel="rbf").fit(A,z)
                opts.append((rmse(m.predict(B),v),f"rbf_{alpha}_{gamma}",m.predict))
    elif model=="polynomial":
        for degree in (1,2,3,4):
            p=PolynomialFeatures(degree=degree,include_bias=False).fit(A)
            m=Ridge(alpha=.05).fit(p.transform(A),z)
            pred=lambda q,p=p,m=m:m.predict(p.transform(q))
            opts.append((rmse(pred(B),v),f"poly_{degree}",pred))
    else:raise ValueError(model)
    _,name,pred=min(opts,key=lambda r:(r[0],r[1]))
    return pred,name,4

def fold_run(task,stage,fold,seed,X,y,I,S,C,P,T,XT=None,yT=None):
    # Test covariates are public. Selection takes only eligible features and returns indices.
    assert len(I)==len(S)==len(C)==32 and len(P)>=QUERY
    assert len(set(np.concatenate([I,S,C,P])))==len(I)+len(S)+len(C)+len(P)
    if XT is None:
        assert not set(T)&set(np.concatenate([I,S,C,P]))
        XT,yT=X,y
    mu=X[I].mean(axis=0);sd=np.where(X[I].std(axis=0)>0,X[I].std(axis=0),1.)
    A,B,D,E,U=(X[I]-mu)/sd,(X[S]-mu)/sd,(X[C]-mu)/sd,(X[P]-mu)/sd,(XT[T]-mu)/sd
    ym=float(y[I].mean()); ys=float(y[I].std()) or 1.
    v,w=(y[S]-ym)/ys,(y[C]-ym)/ys
    base_t=float(np.quantile(nearest(U,A),.9))
    base_c=float(np.quantile(nearest(D,A),.9))
    best_t=float(np.quantile(nearest(U,np.vstack([A,E])),.9))
    # If even all eligible pool features cannot reach the test Q90 relative to
    # the largest attainable calibration Q90, support is impossible for any subset.
    ceiling=bool(best_t<=2*max(base_c,1e-8))
    rows=[];queries={}
    for policy in POLICIES:
        t0,c0=perf_counter(),process_time()
        ii,pairs,cells=select(policy,A,E,U,seed+12345)
        acquired=P[ii];assert len(np.unique(acquired))==QUERY and set(acquired)<=set(P)
        at,ac=perf_counter()-t0,process_time()-c0
        queries[policy]=acquired.tolist()
        L=np.concatenate([I,acquired]); Z=(X[L]-mu)/sd; z=(y[L]-ym)/ys
        cq=float(np.quantile(nearest(D,Z),.9));tq=float(np.quantile(nearest(U,Z),.9))
        support_score=tq/(2*max(cq,1e-8));support=support_score<=1.
        for model in MODELS:
            row=dict(task=task,family=task.rstrip("12"),stage=stage,fold=fold,seed=seed,policy=policy,model=model,
               initial_labels=32,acquired_labels=QUERY,train_labels=len(L),selection_labels=32,calibration_labels=32,paid_labels=len(L)+64,n_test=len(T),
               query_distance_pairs=pairs,query_score_cells=cells,query_elapsed_s=at,query_cpu_s=ac,
               initial_test_d90=base_t,initial_cal_d90=base_c,all_pool_test_d90_lower_bound=best_t,
               possible_support=ceiling,test_d90=tq,cal_d90=cq,support_score=support_score,support_ok=support,
               fit_count=0,expression="",selection_nrmse=None,calibration_nrmse=None,gate_score=FAIL,
               accepted=False,ungated_nrmse=FAIL,physical_rmse=None,bad=True,catastrophic=True,status="failed",
               error="",warning_count=0,warnings="")
            t0,c0=perf_counter(),process_time()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    pred,expr,n=fit_model(model,Z,z,B,v,seed)
                    row.update(fit_count=n,expression=expr)
                    sel,cal=rmse(pred(B),v),rmse(pred(D),w)
                    gate=max(cal/.5,support_score)
                    # Gate computed before test labels are accessed.
                    pt=pred(U)
                    error=rmse(pt,(yT[T]-ym)/ys)
                    row.update(selection_nrmse=sel,calibration_nrmse=cal,gate_score=gate,accepted=gate<=1.,
                        ungated_nrmse=error,physical_rmse=error*ys,bad=error>.5,catastrophic=error>2,status="ok")
                except Exception as exc:
                    row["error"]=f"{type(exc).__name__}: {exc}"
                row["warning_count"]=len(caught)
                row["warnings"]=" | ".join(sorted(set(str(q.message) for q in caught)))
            row.update(fit_elapsed_s=perf_counter()-t0,fit_cpu_s=process_time()-c0)
            rows.append(row)
    return rows,dict(task=task,stage=stage,fold=fold,seed=seed,initial=I.tolist(),selection=S.tolist(),calibration=C.tolist(),
         pool=P.tolist(),test=T.tolist(),test_record="validation" if stage=="measured" else "same_record",queries=queries,
         feature_mean=mu.tolist(),feature_std=sd.tolist(),initial_label_mean=ym,initial_label_std=ys)

def metrics(rows):
    if not rows:return None
    e=np.array([r["ungated_nrmse"] for r in rows])
    by={}
    for f in sorted({r["family"] for r in rows}):
        by[f]=float(np.mean([r["ungated_nrmse"] for r in rows if r["family"]==f]))
    accept=[r for r in rows if r["accepted"]]; bad=[r for r in rows if r["bad"]]
    # Fixed rank cutoffs across pooled task-folds are descriptive matched-coverage curves,
    # not model respecification or a deployment threshold.
    rank=sorted(rows,key=lambda r:(r["gate_score"],r["task"],r["fold"]))
    matched={}
    for cov in (.5,.7):
        n=int(np.ceil(cov*len(rows))); top=rank[:n]
        matched[str(cov)]={"n":n,"coverage":n/len(rows),"risk":sum(r["bad"] for r in top)/n,
                         "catastrophic":sum(r["catastrophic"] for r in top)}
    return dict(n=len(rows),macro_nrmse=float(np.mean(list(by.values()))),mean_nrmse=float(np.mean(e)),
                median_nrmse=float(np.median(e)),max_nrmse=float(e.max()),family_nrmse=by,
                mean_test_d90=float(np.mean([r["test_d90"] for r in rows])),supported=sum(r["support_ok"] for r in rows),
                support_ceiling=sum(r["possible_support"] for r in rows)/len(rows),
                accepted=len(accept),coverage=len(accept)/len(rows),accepted_bad=sum(r["bad"] for r in accept),
                accepted_risk=sum(r["bad"] for r in accept)/len(accept) if accept else None,
                bad=len(bad),catastrophic=sum(r["catastrophic"] for r in rows),
                accepted_catastrophic=sum(r["catastrophic"] for r in accept),matched_coverage=matched,
                failed=sum(r["status"]!="ok" for r in rows),warnings=sum(r["warning_count"] for r in rows),
                paid_labels=sum(r["paid_labels"] for r in rows),fit_count=sum(r["fit_count"] for r in rows),
                query_distance_pairs=sum(r["query_distance_pairs"] for r in rows),query_score_cells=sum(r["query_score_cells"] for r in rows),
                query_cpu_s=float(sum(r["query_cpu_s"] for r in rows)),fit_cpu_s=float(sum(r["fit_cpu_s"] for r in rows)))

def choose_controls(rows):
    def loss(p,m):
        rs=[r for r in rows if r["stage"]=="development" and r["policy"]==p and r["model"]==m]
        return metrics(rs)["macro_nrmse"]
    best=min(("random","spacefill"),key=lambda p:(loss(p,"kernel"),p))
    simple=min(((p,m) for p in ("random","spacefill") for m in ("kernel","polynomial")),key=lambda z:(loss(*z),*z))
    return best,simple

def summary(rows,best,simple):
    groups={s:{p:{m:metrics([r for r in rows if r["policy"]==p and r["model"]==m and r["stage"]==s])
        for m in MODELS} for p in POLICIES} for s in ("development","new_derivative","measured")}
    eval=groups["new_derivative"]
    assert (best,simple)==choose_controls(rows)
    a,b=eval["target"]["kernel"],eval[best]["kernel"]
    criteria={
        "primary_10pct_better_vs_dev_selected_query": a["macro_nrmse"]<=.90*b["macro_nrmse"],
        "no_worse_than_both_query_policies": all(a["macro_nrmse"]<=eval[p]["kernel"]["macro_nrmse"] for p in ("spacefill","random")),
        "no_worse_than_dev_selected_simple_pair":a["macro_nrmse"]<=eval[simple[0]][simple[1]]["macro_nrmse"],
        "distance_10pct_lower_vs_dev_selected_query":a["mean_test_d90"]<=.90*b["mean_test_d90"],
        "no_family_10pct_degradation":all(v<=1.1*b["family_nrmse"][f] for f,v in a["family_nrmse"].items()),
        "catastrophic_count_no_increase":a["catastrophic"]<=b["catastrophic"],
        "accepted_risk_le_5pct":a["accepted_risk"] is not None and a["accepted_risk"]<=.05,
        "coverage_ge_70pct":a["coverage"]>=.7,
        "matched_70pct_risk_no_increase":a["matched_coverage"]["0.7"]["risk"]<=b["matched_coverage"]["0.7"]["risk"],
        "zero_catastrophic_accepted":a["accepted_catastrophic"]==0,
        "zero_failures":a["failed"]==0,
    }
    return dict(protocol="RRA-028",development_selected_query=best,development_selected_simple_pair=list(simple),criteria=criteria,joint_pass=all(criteria.values()),groups=groups)

def run(out):
    verify_sources()
    rows=[];splits=[]
    best=simple=None
    for i,task in enumerate(DEV+EVAL):
        if i==len(DEV):
            best,simple=choose_controls(rows)
            print("Locked controls",best,simple,flush=True)
        stage="development" if task in DEV else "new_derivative"
        directory="rra028" if task in EVAL else "srbench_pilot" if i<4 else "rra024"
        raw=np.genfromtxt(ROOT/f"data/external/{directory}/d_{task}.txt",delimiter=",",names=True)
        assert len(raw)==400 and raw.dtype.names==("label","x","y")
        X=np.column_stack((raw["x"],raw["y"]));y=raw["label"]
        assert np.isfinite(X).all() and np.isfinite(y).all()
        for f in range(4):
            seed=280000+100*i+f
            I,S,C,P,T=partition(X,f,seed)
            r,s=fold_run(task,stage,f,seed,X,y,I,S,C,P,T)
            rows+=r;splits.append(s)
        print(stage,task,flush=True)
    def buck(name):
        d=np.genfromtxt(ROOT/f"data/external/buck/{name}",delimiter=",",names=True)
        return np.column_stack((d["input"][:-1],d["y"][:-1])),d["y"][1:]
    X,y=buck("buck_id.csv");XT,yT=buck("buck_valid.csv")
    for f in range(4):
        seed=289000+f
        p=np.random.default_rng(seed).permutation(len(X))
        I,S,C,P=p[:32],p[32:64],p[64:96],np.sort(p[96:])
        T=np.arange(f*200,(f+1)*200)
        r,s=fold_run("buck","measured",f,seed,X,y,I,S,C,P,T,XT,yT);rows+=r;splits.append(s)
    assert len(rows)==540
    out.mkdir(parents=True,exist_ok=True)
    with (out/"runs.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    (out/"splits.json").write_text(json.dumps(splits,separators=(",",":"))+"\n")
    o=summary(rows,best,simple);o.update(record_count=len(rows),source_manifest_sha256=sha(MANIFEST),protocol_sha256=sha(PROTOCOL),
        runner_sha256=sha(Path(__file__)),rra024_dependency_sha256=sha(ROOT/"scripts/run_rra_024.py"),
        python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__,gplearn=gplearn.__version__)
    (out/"summary.json").write_text(json.dumps(o,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"best":o["development_selected_query"],"criteria":o["criteria"],"joint_pass":o["joint_pass"]},indent=2))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=ROOT/"experiments/rra/rra028")
    p.add_argument("--smoke",action="store_true")
    a=p.parse_args()
    assert (np.__version__,sklearn.__version__,gplearn.__version__)==("2.3.5","1.8.0","0.4.3")
    if a.smoke:
        X=np.random.default_rng(10).uniform(-1,1,(400,2));y=X[:,0]**2+.1*X[:,1]
        I,S,C,P,T=partition(X,1,4)
        r,s=fold_run("toy","development",1,4,X,y,I,S,C,P,T)
        assert len(r)==9 and all(z["status"]=="ok" for z in r)
        assert all(not set(q)&set(T) and len(set(q))==QUERY for q in s["queries"].values())
        print("toy smoke passed")
        return
    run(a.output)

if __name__=="__main__":main()
