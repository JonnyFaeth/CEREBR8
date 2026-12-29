"""RRA-014: external measured time-series, chronology and matched label budgets."""
import csv,hashlib,platform
from collections import defaultdict
from pathlib import Path
from statistics import mean,pstdev
from math import sqrt
from random import Random
from time import perf_counter
from .rra_continuous import features,dot
from .rra_challenge import fit12
from .rra_verification import quantile
from .rra_abstraction import write_run
ROOT=Path(__file__).resolve().parents[1]/"data"/"external"/"rra014"
SPECS={"sunspots":(180,60,18,309,"bf1aec0ce46612fb472d08b66a43115538f405d5"),
       "nile":(60,20,12,100,"b72f66d2822a493e345e9b3c0341f50664eb1b99")}
POLICIES=("random","sampled","full","ridge_linear","lasso_poly2","persistence")
SEEDS=tuple(range(1400,1412))
def load_series(dataset):
    p=ROOT/(dataset+".csv");raw=p.read_bytes()
    blob=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    assert blob==SPECS[dataset][-1],"external source checksum mismatch"
    with p.open() as f:
        rows=list(csv.reader(f))[1:]
    years=[int(float(r[0])) for r in rows];y=[float(r[1]) for r in rows]
    assert len(y)==SPECS[dataset][3] and all(b==a+1 for a,b in zip(years,years[1:]))
    return years,y
def partitions(dataset):
    years,y=load_series(dataset);n,c,budget,*_=SPECS[dataset]
    ids=list(range(2,n,3))
    assert max(ids)<n and not set(ids)&{j for i in ids for j in (i-1,i-2)}
    visible=[y[j] for i in ids for j in (i-1,i-2)];mu=mean(visible);sd=pstdev(visible) or 1.
    coord=lambda i:((y[i-1]-mu)/sd,(y[i-2]-mu)/sd)
    pool=[coord(i) for i in ids]
    return years,y,n,c,budget,ids,mu,sd,coord,pool
def external_fit(pool,observe,budget,policy,seed):
    from sklearn.linear_model import Ridge,Lasso
    rng=Random(seed);unused=list(range(len(pool)));chosen=[]
    for _ in range(budget):
        i=rng.choice(unused);unused.remove(i);chosen.append(i)
    if policy=="ridge_linear":
        transform=lambda q:(1.,*q);model=Ridge(alpha=.1,fit_intercept=False,solver="cholesky")
    else:
        transform=features;model=Lasso(alpha=.01,fit_intercept=False,max_iter=10000,tol=1e-6,selection="cyclic")
    model.fit([transform(pool[i]) for i in chosen],[observe(i) for i in chosen])
    coef=tuple(map(float,model.coef_))
    return lambda q:dot(coef,transform(q)),chosen
def rows14(dataset,seed):
    years,y,n,c,budget,ids,mu,sd,coord,pool=partitions(dataset);rows=[]
    def observe(i):return (y[ids[i]]-mu)/sd
    for p in POLICIES:
        begin=perf_counter()
        if p=="persistence":predict=lambda q:q[0];chosen=[];work=None
        elif p in ("ridge_linear","lasso_poly2"):
            predict,chosen=external_fit(pool,observe,budget,p,seed);work=None
        else:predict,coef,work,chosen,_=fit12(pool,observe,p,seed,0,budget,None)
        pred=lambda i:mu+sd*predict(coord(i))
        cal_res=[abs(pred(i)-y[i]) for i in range(n,n+c)]
        q=quantile(cal_res)
        seconds=perf_counter()-begin
        for i in range(n+c,len(y)):
            prediction=pred(i)
            rows.append(dict(dataset=dataset,seed=seed,policy=p,year=years[i],observed=y[i],prediction=prediction,
                squared_error=(prediction-y[i])**2,abs_error=abs(prediction-y[i]),interval_low=prediction-q,interval_high=prediction+q,
                interval_covered=int(abs(prediction-y[i])<=q),training_labels=len(chosen),calibration_labels=c,
                train_years=";".join(str(years[ids[j]]) for j in chosen),work=work,elapsed_s=seconds))
    return rows
def summarize14(rows):
    out={};gates={}
    for dataset in SPECS:
        out[dataset]={}
        for p in POLICIES:
            rs=[r for r in rows if r["dataset"]==dataset and r["policy"]==p]
            byseed=defaultdict(list)
            for r in rs:byseed[r["seed"]].append(r)
            rmses=[sqrt(mean(r["squared_error"] for r in qs)) for qs in byseed.values()]
            out[dataset][p]=dict(predictions=len(rs),replicates=len(byseed),test_years=len(next(iter(byseed.values()))),
              mean_rmse=mean(rmses),per_seed_rmse={str(s):sqrt(mean(r["squared_error"] for r in qs)) for s,qs in byseed.items()},
              mae=mean(r["abs_error"] for r in rs),interval_coverage=mean(r["interval_covered"] for r in rs),
              mean_interval_width=mean(r["interval_high"]-r["interval_low"] for r in rs),
              training_labels=rs[0]["training_labels"],calibration_labels=rs[0]["calibration_labels"])
        d=out[dataset];best=min((p for p in POLICIES if p!="sampled"),key=lambda p:d[p]["mean_rmse"])
        gain=1-d["sampled"]["mean_rmse"]/d[best]["mean_rmse"]
        gates[dataset]=dict(best_other=best,rmse_reduction=gain,interval_coverage=d["sampled"]["interval_coverage"],
          pass_gate=gain>=.05 and d["sampled"]["interval_coverage"]>=.85)
    return dict(datasets=out,h14=dict(dataset_gates=gates,pass_gate=all(g["pass_gate"] for g in gates.values())))
def experiment14(output,seeds=SEEDS):
    import sklearn
    rows=[r for d in SPECS for s in seeds for r in rows14(d,s)]
    return write_run(output,rows,dict(protocol="RRA-014",python=platform.python_version(),sklearn=sklearn.__version__,summary=summarize14(rows)))
