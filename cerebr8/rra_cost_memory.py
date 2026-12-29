"""RRA-025: source-inclusive budgeted transfer, controlled synthetic worlds."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import lzma
import platform
import time
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import mean

import numpy as np

from .rra_grammar import depth, nodes, expr, eval_ast, random_ast, mutate
from .rra_rep_memory import canonical, subtrees, candidate, pred, rank, selection, audit, evaluate

SPLITS = {
    "development": tuple(range(2500, 2504)),
    "evaluation": tuple(range(2510, 2518)),
}
HORIZON = 32
SOURCE_WORLDS = 16
SOURCE_LABELS = 84
SOURCE_FITS = 64
TARGET_LABELS = 84
TARGET_FITS = 32
EXTRA_LABELS = SOURCE_WORLDS * SOURCE_LABELS // HORIZON
EXTRA_FITS = SOURCE_WORLDS * SOURCE_FITS // HORIZON
POLICIES = tuple(f"{m}_{q}" for m in ("empty", "sham", "memory") for q in ("random", "disagreement"))
PRIMARY = "memory_disagreement"
FAMILIES = ("related_sin", "related_tanh", "unrelated", "rational_stress")

def budget(memory):
    return (48, 30, 64) if memory == "empty" else (24, 12, 32)

def make_world(block, i, source=False):
    # Separate child seed namespaces, no sharing target observations with source.
    rng = np.random.default_rng(np.random.SeedSequence([250025, block, int(source), i]))
    k = i // 8
    # Source families are different from the prior RRA-023 experiment.
    if source:
        tree = (("sin", ("mul", "x", "u")), ("tanh", ("add", "x", "u")))[k]
    else:
        tree = (
            ("rbf", ("sin", ("mul", "x", "u"))),
            ("sin", ("tanh", ("add", "x", "u"))),
            ("mul", ("cos", ("sq", "x")), ("sin", "u")),
            None,
        )[k]
    tree = canonical(tree) if tree else None
    a,b,c,d = rng.uniform(-.35,.35,4)
    e = rng.choice((-1.,1.)) * rng.uniform(.65,1.1)
    sigma = (.03,.10)[i%2]
    def g(x,u):
        if tree is None:
            return 1/(.25+(x-.6*u)**2)
        return eval_ast(tree, np.stack(np.broadcast_arrays(x,u),axis=-1))
    def f(x,u):
        return a+b*x+c*u+d*x*u+e*g(x,u)
    def pts(n,r):
        return rng.uniform(-r,r,(n,2))
    def ys(q):
        return f(q[:,0],q[:,1])+rng.normal(0,sigma,len(q))
    train = pts(48,.8)
    sel = pts(30,1)
    pool = np.concatenate([rng.uniform(0,1.25,(24,2))*sign for sign in np.array([(-1,-1),(-1,1),(1,-1),(1,1)])])
    iid,ch,test,probe=pts(24,1),pts(12,1.5),pts(48,1.25),pts(64,1.5)
    rolls=[(rng.uniform(-.5,.5),rng.uniform(-1,1,12)) for _ in range(3)]
    return dict(k=k,train=train,ty=ys(train),sel=sel,sy=ys(sel),pool=pool,py=ys(pool),
                iid=iid,iy=ys(iid),ch=ch,cy=ys(ch),test=test,probe=probe,rolls=rolls,
                f=f,g=g,exact=tree,sigma=sigma)

def query_ids(query, models, pool, seed):
    rng=Random(seed)
    cost=0
    if query == "disagreement":
        committee=sorted(models,key=rank)[:6]
        scores=np.std([pred(c,pool) for c in committee],axis=0)
        cost=sum(c["n"]*len(pool) for c in committee)
    else:
        scores=None
    result=[]
    for start in range(0,len(pool),24):
        idx=list(range(start,start+24))
        result.extend(sorted(idx,key=lambda j:(-scores[j],j))[:3] if scores is not None else rng.sample(idx,3))
    return result,cost

def search(w, seed, archive=(), query="random", source=False, memory="empty"):
    """No evaluator truth passed to proposal/selection logic; only permitted labels."""
    start=time.process_time()
    ntrain,nsel,nfits=(24,24,SOURCE_FITS) if source else budget(memory)
    train,ty=w["train"][:ntrain],w["ty"][:ntrain]
    sel,sy=w["sel"][:nsel],w["sy"][:nsel]
    pool=w["pool"]
    reveal=lambda j:w["py"][j]
    rng=Random(seed)
    if archive:
        rot=seed % len(archive)
        archive=archive[rot:]+archive[:rot]
    seen=set()
    models=[]
    retrieval=[]
    work=0
    ids=[]
    for i in range(nfits):
        if not source and i==nfits//2:
            ids,cost=query_ids(query,models,pool,seed+1000003)
            work+=cost
            sel=np.concatenate([sel,pool[ids]])
            sy=np.concatenate([sy,[reveal(j) for j in ids]])
            for c in models:work+=selection(c,sel,sy)
        best=min(models,key=rank)["t"] if models else None
        for attempt in range(10000):
            origin=""
            mode="random"
            if archive and i<min(8,len(archive)) and attempt==0:
                t=archive[i];origin=expr(t);mode="retrieve"
            elif not source and i>=nfits//2 and rng.random()<.8:
                if archive and rng.random()<.5:
                    base=rng.choice(archive);origin=expr(base);mode="archive_mutation"
                else:
                    base=best;mode="best_mutation"
                t=mutate(rng,base)
            else:
                t=random_ast(rng,rng.choice((1,2,3,4)))
            t=canonical(t)
            s=expr(t)
            if 0<depth(t)<=4 and s not in seen:break
        else:raise RuntimeError("candidate grammar exhausted")
        c=candidate(train,ty,t,False)
        models.append(c);seen.add(s)
        work+=c["n"]*len(ty)+selection(c,sel,sy)
        c["origin"]=origin;c["mode"]=mode
        if origin:retrieval.append([i,mode,origin,s])
    chosen=min(models,key=rank)
    ev=audit(chosen,w["iid"],w["iy"],w["ch"],w["cy"],w["sigma"])
    work+=chosen["n"]*(len(w["iid"])+len(w["ch"]))
    elapsed=time.process_time()-start
    return chosen,models,dict(fits=len(models),paid_labels=ntrain+nsel+len(ids)+len(w["iid"])+len(w["ch"]),
        train_labels=ntrain,selection_labels=nsel+len(ids),iid_labels=len(w["iid"]),challenge_labels=len(w["ch"]),
        query_selected=";".join(map(str,ids)),retrieval=json.dumps(retrieval,separators=(",",":")),
        retrieval_count=len(retrieval),chosen_origin=chosen["origin"],chosen_mode=chosen["mode"],
        candidate_sequence_sha256=hashlib.sha256("\n".join(c["s"] for c in models).encode()).hexdigest(),
        chosen=chosen["s"],coefficient=";".join(map(str,chosen["c"])),selection_mse=chosen["mse"],
        feature_cost=work,process_seconds=elapsed,**ev)

def truth_outcome(c,w,archive):
    ev=evaluate(c,w["test"],w["probe"],w["rolls"],w["f"],w["g"],w["exact"],archive)
    std=max(.05,float(np.std(w["f"](w["test"][:,0],w["test"][:,1]))))
    return dict(**ev,nrmse=ev["test_rmse"]/std,truth_sd=std)

def allowed_observations(w):
    return {k:w[k] for k in ("train","ty","sel","sy","pool","py","iid","iy","ch","cy","sigma")}

def source_archive(block):
    entries=defaultdict(list);trees={};unselected={}
    rows=[]
    for i in range(SOURCE_WORLDS):
        w=make_world(block,i,True)
        c,models,r=search(allowed_observations(w),block*1000+i,source=True)
        work_start=time.process_time()
        if r["accepted"]:
            for t in {expr(t):t for t in subtrees(c["t"])}.values():
                name=expr(t);trees[name]=t
                entries[name].append({"source_episode":i,"gate_score":r["gate_score"],"source_expression":c["s"]})
        for m in models:
            if m is not c:
                for t in subtrees(m["t"]):
                    unselected[expr(t)]=t
        # Only archive construction and paid observation work are learner cost.
        r["process_seconds"]+=time.process_time()-work_start
        rows.append(dict(seed=block,episode=i,family=w["k"],noise=w["sigma"],**r,**truth_outcome(c,w,())))
    start=time.process_time()
    ranked=sorted(entries,key=lambda name:(-len(entries[name]),mean(x["gate_score"] for x in entries[name]),name))[:8]
    memory=tuple(trees[name] for name in ranked)
    # Same size, prefer same AST depth; draw from nonwinning source candidate subtrees.
    # No evaluator truth is consulted. Chance usefulness remains possible.
    rng=Random(block*1000+777);sham=[];used=set(ranked)
    for t in memory:
        eligible=[name for name in sorted(unselected) if name not in used and depth(unselected[name])==depth(t)]
        if not eligible:eligible=[name for name in sorted(unselected) if name not in used]
        if not eligible:raise RuntimeError("sham archive exhausted")
        name=rng.choice(eligible);used.add(name);sham.append(unselected[name])
    extra_cpu=time.process_time()-start
    meta=dict(seed=block,memory=[dict(expression=name,tree=trees[name],provenance=entries[name]) for name in ranked],
              sham=[dict(expression=expr(t),tree=t) for t in sham],
              source_labels=sum(r["paid_labels"] for r in rows),source_fits=sum(r["fits"] for r in rows),
              source_feature_cost=sum(r["feature_cost"] for r in rows),
              source_process_seconds=sum(r["process_seconds"] for r in rows)+extra_cpu)
    assert meta["source_labels"]==SOURCE_WORLDS*SOURCE_LABELS
    assert meta["source_fits"]==SOURCE_WORLDS*SOURCE_FITS
    return memory,tuple(sham),rows,meta

def run_block(split,block):
    mem,sham,source_rows,meta=source_archive(block)
    archive_by={"memory":mem,"sham":sham,"empty":()}
    rows=[]
    for i in range(HORIZON):
        w=make_world(block,i)
        for policy in POLICIES:
            mode,query=policy.split("_")
            archive=archive_by[mode]
            c,_,r=search(allowed_observations(w),block*1000+i+500,archive=archive,query=query,memory=mode)
            charged=mode!="empty"
            r.update(amortized_source_labels=meta["source_labels"]/HORIZON if charged else 0,
                     amortized_source_fits=meta["source_fits"]/HORIZON if charged else 0,
                     total_labels=r["paid_labels"]+(meta["source_labels"]/HORIZON if charged else 0),
                     total_fits=r["fits"]+(meta["source_fits"]/HORIZON if charged else 0),
                     total_feature_cost=r["feature_cost"]+(meta["source_feature_cost"]/HORIZON if charged else 0),
                     total_process_seconds=r["process_seconds"]+(meta["source_process_seconds"]/HORIZON if charged else 0),
                     archive_size=len(archive))
            assert r["total_labels"]==TARGET_LABELS+EXTRA_LABELS
            assert r["total_fits"]==TARGET_FITS+EXTRA_FITS
            rows.append(dict(split=split,seed=block,episode=i,family=FAMILIES[w["k"]],
                             stress=int(w["k"]==3),noise=w["sigma"],policy=policy,**r,
                             **truth_outcome(c,w,archive)))
    return rows,source_rows,meta

def bootstrap_risk(rs,draws=10000):
    seeds=sorted({r["seed"] for r in rs})
    pairs=np.array([[sum(r["accepted"] and not r["correct"] for r in rs if r["seed"]==s),
                     sum(r["accepted"] for r in rs if r["seed"]==s)] for s in seeds])
    rng=np.random.default_rng(250026)
    sums=pairs[rng.integers(0,len(seeds),(draws,len(seeds)))].sum(axis=1)
    risk=np.divide(sums[:,0],sums[:,1],out=np.ones(draws),where=sums[:,1]>0)
    return float(np.quantile(risk,.95))

def stats(rs):
    ac=[r for r in rs if r["accepted"]];il=[r for r in rs if not r["stress"]];st=[r for r in rs if r["stress"]]
    rel=[r for r in rs if r["family"].startswith("related")]
    wrong=sum(not r["correct"] for r in ac)
    m=dict(n=len(rs),accepted=len(ac),wrong=wrong,risk=wrong/len(ac) if ac else None,
           inlib=mean(r["accepted"] for r in il),stress_reject=mean(not r["accepted"] for r in st),
           risk_upper95_descriptive=bootstrap_risk(rs),exact=sum(r["structural"] for r in il),
           semantic=sum(r["semantic"] for r in il),related_nrmse=mean(r["nrmse"] for r in rel),
           related_rmse=mean(r["test_rmse"] for r in rel),
           related_exact=sum(r["structural"] for r in rel),related_semantic=sum(r["semantic"] for r in rel),
           related_subtree_reuse=mean(r["reuse"] for r in rel),
           chosen_direct_or_mutated_archive=sum(bool(r["chosen_origin"]) for r in rel),
           mean_archive_size=mean(r["archive_size"] for r in rs),
           families={f:dict(n=len(fr),nrmse=mean(r["nrmse"] for r in fr),accepted=sum(r["accepted"] for r in fr),
                            exact=sum(r["structural"] for r in fr),semantic=sum(r["semantic"] for r in fr))
                     for f in FAMILIES if (fr:=[r for r in rs if r["family"]==f])})
    for name in ("paid_labels","fits","feature_cost","process_seconds","total_labels","total_fits","total_feature_cost","total_process_seconds","retrieval_count"):
        m["mean_"+name]=mean(r[name] for r in rs)
    return m

def compare(rs, baseline):
    seeds=sorted({r["seed"] for r in rs})
    a=[]
    for s in seeds:
        a.append([mean(r["nrmse"] for r in rs if r["seed"]==s and r["policy"]==p and r["family"].startswith("related"))
                  for p in (PRIMARY,baseline)])
    a=np.asarray(a)
    rng=np.random.default_rng(250027)
    boot=a[rng.integers(0,len(seeds),(10000,len(seeds)))].mean(axis=1)
    point=a.mean(axis=0)
    delta=100*(1-boot[:,0]/np.maximum(1e-15,boot[:,1]))
    return dict(reduction_pct=float(100*(1-point[0]/point[1])),
                interval95_pct=[float(v) for v in np.quantile(delta,[.025,.975])],
                blocks=len(seeds))

def summarize(rows,src,archives):
    out={split:{p:stats([r for r in rows if r["split"]==split and r["policy"]==p]) for p in POLICIES}
         for split in SPLITS}
    controls=[p for p in POLICIES if not p.startswith("memory")]
    baseline=min(controls,key=lambda p:(out["development"][p]["related_nrmse"],p))
    ev=out["evaluation"];a,b=ev[PRIMARY],ev[baseline]
    comparisons={p:compare([r for r in rows if r["split"]=="evaluation"],p) for p in POLICIES if p!=PRIMARY}
    performance=comparisons[baseline]["reduction_pct"]>=10 and comparisons[baseline]["interval95_pct"][0]>0
    family_robust=(all(a["families"][f]["nrmse"]<b["families"][f]["nrmse"] for f in FAMILIES[:2])
                   and a["families"]["unrelated"]["nrmse"]<=1.10*b["families"]["unrelated"]["nrmse"])
    gate=(a["risk"] is not None and a["risk"]<=.05 and a["risk_upper95_descriptive"]<=.10
          and a["inlib"]>=.70 and a["stress_reject"]>=.80 and a["accepted"]>=20
          and all(a["families"][f]["accepted"]>=5 for f in FAMILIES[:3]))
    cost=all(r["total_labels"]==TARGET_LABELS+EXTRA_LABELS and r["total_fits"]==TARGET_FITS+EXTRA_FITS for r in rows)
    return dict(protocol="RRA-025",status="synthetic exploratory same-host; not independent replication",
                python=platform.python_version(),numpy=np.__version__,source_worlds=len(src),target_policy_rows=len(rows),
                budget=dict(horizon=HORIZON,source_worlds_per_block=SOURCE_WORLDS,source_labels_per_world=SOURCE_LABELS,
                    source_fits_per_world=SOURCE_FITS,memory_online_labels=TARGET_LABELS,memory_online_fits=TARGET_FITS,
                    equal_total_labels=TARGET_LABELS+EXTRA_LABELS,equal_total_fits=TARGET_FITS+EXTRA_FITS),
                source_accepted=sum(r["accepted"] for r in src),source_wrong=sum(r["accepted"] and not r["correct"] for r in src),
                archive_sizes=[len(m["memory"]) for m in archives],chosen_baseline_from_development=baseline,
                splits=out,paired_eval_comparisons=comparisons,performance_pass=performance,
                family_robustness_pass=family_robust,verification_pass=gate,budget_pass=cost,
                h25=performance and family_robust and gate and cost)

def write_csv(path,rows):
    # Timing is retained in raw ledgers; deterministic replay excludes *_seconds fields.
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    path.write_bytes(lzma.compress(s.getvalue().encode(),preset=6))

def experiment25(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    rows=[];src=[];archives=[]
    for split,blocks in SPLITS.items():
        for block in blocks:
            r,s,m=run_block(split,block);rows.extend(r);src.extend(s);archives.append(dict(split=split,**m))
            print(f"{split} block {block}: {len(m['memory'])} archive entries, {len(r)} target rows",flush=True)
    summary=summarize(rows,src,archives)
    write_csv(output/"worlds.csv.xz",rows)
    write_csv(output/"source_worlds.csv.xz",src)
    (output/"archives.json.xz").write_bytes(lzma.compress((json.dumps(archives,indent=2,allow_nan=False)+"\n").encode(),preset=6))
    (output/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    return summary
