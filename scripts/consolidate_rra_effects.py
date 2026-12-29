"""Retrospective paired cluster summaries of the fixed 022/023 archives."""
from pathlib import Path
from collections import defaultdict
import argparse,csv,io,lzma,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def rows(v):
    p=ROOT/f"experiments/rra/rra0{v}"
    q=p/"worlds.csv.xz";raw=lzma.decompress(q.read_bytes()) if q.exists() else b"".join(lzma.decompress(x.read_bytes()) for x in sorted(p.glob("worlds.part*.csv.xz")))
    return list(csv.DictReader(io.StringIO(raw.decode())))
def summary(x,point):
    return dict(point=float(point),p025=float(np.quantile(x,.025)),p975=float(np.quantile(x,.975)))
def memory(draws=10000):
    r=[x for x in rows(23) if x["split"]=="evaluation"]
    pols=("random","feedback","disagreement","memory_random","memory_disagreement")
    seeds=sorted({int(x["seed"]) for x in r})
    rel=[x for x in r if int(x["family"])<2]
    metrics={}
    for p in pols:
        a=[x for x in rel if x["policy"]==p];full=[x for x in r if x["policy"]==p]
        assert len(a)==128 and len(full)==256
        metrics[p]=dict(related_rmse=float(np.mean([float(x["test_rmse"]) for x in a])),exact=sum(int(x["structural"]) for x in a),mean_online_node_row=float(np.mean([float(x["feature_cost"]) for x in full])),accepted=sum(int(x["accepted"]) for x in full),incorrect_admitted=sum(int(x["accepted"]) and not int(x["correct"]) for x in full))
    arr=np.empty((len(pols),len(seeds),8));exact=np.empty_like(arr)
    for i,p in enumerate(pols):
        for j,s in enumerate(seeds):
            a=sorted([x for x in rel if x["policy"]==p and int(x["seed"])==s],key=lambda x:int(x["episode"]))
            assert len(a)==8
            arr[i,j]=[float(x["test_rmse"]) for x in a];exact[i,j]=[int(x["structural"]) for x in a]
    rng=np.random.default_rng(260023);idx=rng.integers(0,len(seeds),(draws,len(seeds)))
    # Preserve pairing; average equally sized clusters and all eight related tasks.
    scores=arr.mean(axis=2)[:,idx].mean(axis=2);ex=exact.mean(axis=2)[:,idx].mean(axis=2)
    primary=len(pols)-1;point=arr.mean(axis=(1,2));pe=exact.mean(axis=(1,2))
    compare={p:dict(relative_rmse_reduction=summary(1-scores[primary]/scores[i],1-point[primary]/point[i]),exact_recovery_difference_pp=summary(100*(ex[primary]-ex[i]),100*(pe[primary]-pe[i]))) for i,p in enumerate(pols[:-1])}
    full=[x for x in r if x["policy"]=="memory_disagreement"]
    risk_nums=np.array([[sum(int(x["accepted"]) and not int(x["correct"]) for x in full if int(x["seed"])==s),sum(int(x["accepted"]) for x in full if int(x["seed"])==s),sum(int(x["accepted"]) for x in full if int(x["seed"])==s and x["stress"]=="0")] for s in seeds])
    boot=risk_nums[idx].sum(axis=1);risk=np.divide(boot[:,0],boot[:,1],out=np.ones(len(boot)),where=boot[:,1]>0)
    source=json.load(open(ROOT/"experiments/rra/rra023/summary.json"))["summary"]["source"]
    cost={str(n):dict(additional_labels_per_task=source["source_labels"]/n,additional_fits_per_task=source["source_fits"]/n,additional_node_row_per_task=source["source_feature_cost"]/n,total_memory_labels_per_task=84+source["source_labels"]/n,total_memory_fits_per_task=32+source["source_fits"]/n) for n in (128,256)}
    return dict(seed_clusters=len(seeds),related_worlds=128,all_eval_worlds=256,metrics=metrics,comparisons=compare,primary_accepted_risk=summary(risk,risk_nums[:,0].sum()/risk_nums[:,1].sum()),primary_inlibrary_coverage=summary(boot[:,2]/192,risk_nums[:,2].sum()/192),amortization=cost)
def solver(draws=10000):
    r=rows(22);methods=("ridge","lasso","omp","stlsq","adaptive");groups=sorted({(x["benchmark"],x["noise"]) for x in r})
    # Each simulated group has same identification seed sequence; generator has different acquisition seeds.
    cube=np.empty((len(methods),len(groups),16,3))
    for i,p in enumerate(methods):
        for j,(g,n) in enumerate(groups):
            a=sorted([x for x in r if x["benchmark"]==g and x["noise"]==n and (x["policy"]=="adaptive" if p=="adaptive" else x["policy"]=="fixed" and x["method"]==p)],key=lambda x:int(x["seed"]))
            assert len(a)==16
            cube[i,j]=[[float(x[k])/(1 if g=="generator" else .15) for k in ("test_one","test_roll5","test_roll20")] for x in a]
    rng=np.random.default_rng(260022);sim=rng.integers(0,16,(draws,16));measured=rng.integers(0,16,(draws,16))
    points=cube.mean(axis=2).max(axis=(1,2));worst=np.empty((len(methods),draws,len(groups)))
    for j,(g,n) in enumerate(groups):
        ind=measured if g=="generator" else sim
        worst[:,:,j]=cube[:,j,ind,:].mean(axis=2).max(axis=2)
    worst=worst.max(axis=2);best=worst[:-1].min(axis=0)
    return dict(groups=[list(g) for g in groups],point_worst={p:float(v) for p,v in zip(methods,points)},relative_reduction=summary(1-worst[-1]/best,1-points[-1]/points[:-1].min()),note="Measured resampling is conditional on a single recording; not a population CI.")
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=ROOT/"experiments/rra_consolidation/retrospective_effects.json");a=p.parse_args()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    out=dict(status="retrospective descriptive only",draws=10000,solver=solver(),memory=memory())
    a.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n");print(json.dumps(out,indent=2))
if __name__=="__main__":main()
