"""RRA-027: source-inclusive applicability routing with charged scouting."""
from __future__ import annotations

import hashlib
import json
import lzma
import platform
import time
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import mean

import numpy as np

from .rra_cost_memory import (
    HORIZON, SOURCE_LABELS, SOURCE_FITS, SOURCE_WORLDS, EXTRA_LABELS,
    EXTRA_FITS, TARGET_LABELS, TARGET_FITS, source_archive, truth_outcome, write_csv,
)
from .rra_grammar import depth, expr, eval_ast, random_ast, mutate
from .rra_rep_memory import canonical, candidate, pred, rank, selection, audit

SPLITS = {"development": tuple(range(2700, 2704)), "evaluation": tuple(range(2710, 2718))}
FAMILIES = ("related_sin", "related_tanh", "unrelated", "mixed", "rational_stress")
KNOWN = FAMILIES[:3]
POLICIES = ("always_empty", "always_memory", "balanced_search", "router", "sham_router")
PRIMARY = "router"
SCOUT = 8
RELATED = (("tanh", ("sin", ("mul", "x", "u"))), ("cos", ("tanh", ("add", "x", "u"))))
UNRELATED = ("mul", ("sin", ("sq", "x")), ("cos", "u"))


def make_target(block, i):
    rng = np.random.default_rng(np.random.SeedSequence([270027, block, i]))
    family = FAMILIES[0 if i < 4 else 1 if i < 8 else 2 if i < 16 else 3 if i < 24 else 4]
    alpha = (0.25, 0.50, 0.75)[(i-16) % 3] if family == "mixed" else None
    mixture_tree = RELATED[(i-16) // 4] if family == "mixed" else None
    tree = {"related_sin": RELATED[0], "related_tanh": RELATED[1], "unrelated": UNRELATED}.get(family)
    tree = canonical(tree) if tree else None
    a,b,c,d = rng.uniform(-.35,.35,4)
    e = rng.choice((-1.,1.))*rng.uniform(.65,1.1)
    sigma = (.03,.10)[i%2]
    def g(x,u):
        q = np.stack(np.broadcast_arrays(x,u),axis=-1)
        if tree is not None:
            return eval_ast(tree,q)
        if family == "mixed":
            return alpha*eval_ast(mixture_tree,q)+(1-alpha)*eval_ast(UNRELATED,q)
        return 1/(.22+(x+.45*u)**2)
    def f(x,u):
        return a+b*x+c*u+d*x*u+e*g(x,u)
    def pts(n,r):
        return rng.uniform(-r,r,(n,2))
    def ys(q):
        return f(q[:,0],q[:,1])+rng.normal(0,sigma,len(q))
    train,sel,route = pts(48,.8),pts(30,1),pts(12,1.35)
    iid,ch,test,probe = pts(24,1),pts(12,1.5),pts(48,1.25),pts(64,1.5)
    rolls=[(rng.uniform(-.5,.5),rng.uniform(-1,1,12)) for _ in range(3)]
    return dict(family=family,alpha=alpha,train=train,ty=ys(train),sel=sel,sy=ys(sel),
                route=route,ry=ys(route),iid=iid,iy=ys(iid),ch=ch,cy=ys(ch),
                test=test,probe=probe,rolls=rolls,f=f,g=g,exact=tree,sigma=sigma)


def observed(w):
    return {k:w[k] for k in ("train","ty","sel","sy","route","ry","iid","iy","ch","cy","sigma")}


def choose_route(memory_available, mem_selection, scratch_selection, mem_route, scratch_route):
    """MSE inputs; 5% relative RMSE improvement on routing labels and 10% selection guard."""
    if memory_available and mem_route <= .95**2*scratch_route and mem_selection <= 1.10**2*scratch_selection:
        return "memory"
    return "scratch"


def search(w,seed,policy,archive=()):
    """Only observed training, selection, routing and independent verification enter learner."""
    start = time.process_time()
    empty = policy == "always_empty"
    ntrain,nsel,nfits = (48,30,64) if empty else (24,12,32)
    train,ty = w["train"][:ntrain],w["ty"][:ntrain]
    initial,iy = w["sel"][:nsel],w["sy"][:nsel]
    combined,cy = np.concatenate((initial,w["route"])),np.concatenate((iy,w["ry"]))
    arms={"memory":[],"scratch":[]}
    rngs={"memory":Random(seed+785018),"scratch":Random(seed+17312)}
    if archive:
        rot=seed%len(archive);archive=archive[rot:]+archive[:rot]
    seen=set();history=[];work=0;retrieval=[]
    def add(arm,after_route):
        nonlocal work
        rng=rngs[arm];models=arms[arm];i=len(models)
        use_archive=arm=="memory" and bool(archive)
        selected=min(models,key=rank)["t"] if models else None
        for attempt in range(10000):
            origin="";mode="random"
            # Up to four direct retrievals; next scouts include archive compositions.
            if use_archive and i<min(4,len(archive)) and attempt==0:
                t=archive[i];origin=expr(t);mode="retrieve"
            elif use_archive and i<SCOUT and rng.random()<.8:
                base=rng.choice(archive);t=mutate(rng,base);origin=expr(base);mode="archive_mutation"
            elif i>=SCOUT and selected is not None and rng.random()<.8:
                if use_archive and rng.random()<.5:
                    base=rng.choice(archive);origin=expr(base);mode="archive_mutation"
                else:
                    base=selected;mode="best_mutation"
                t=mutate(rng,base)
            else:
                t=random_ast(rng,rng.choice((1,2,3,4)))
            t=canonical(t);s=expr(t)
            if 0<depth(t)<=4 and s not in seen:
                break
        else:
            raise RuntimeError("candidate grammar exhausted")
        c=candidate(train,ty,t,False);c.update(origin=origin,mode=mode,arm=arm)
        sx,sy=(combined,cy) if after_route else (initial,iy)
        work+=c["n"]*len(train)+selection(c,sx,sy)
        seen.add(s);models.append(c);history.append(c)
        if origin:
            retrieval.append([len(history)-1,arm,mode,origin,s])
        return c
    dual=policy in ("router","sham_router","balanced_search")
    active=("scratch","memory") if dual else (("scratch",) if empty else ("memory",))
    for arm in active:
        for _ in range(SCOUT):
            add(arm,False)
    scout={a:min(arms[a],key=rank) for a in active}
    sr={a:scout[a]["mse"] for a in active}
    rr={}
    for arm,c in scout.items():
        rr[arm]=float(np.mean((pred(c,w["route"])-w["ry"])**2));work+=c["n"]*len(w["ry"])
    if policy in ("router","sham_router"):
        route=choose_route(bool(archive),sr["memory"],sr["scratch"],rr["memory"],rr["scratch"])
    elif policy=="balanced_search":
        route="both"
    else:
        route=active[0]
    # Routing observations now become paid selection evidence for all fitted candidates.
    for c in history:
        work+=selection(c,combined,cy)
    if route=="both":
        for arm in active:
            while len(arms[arm])<nfits//2:
                add(arm,True)
        chosen=min(history,key=rank)
    else:
        while len(history)<nfits:
            add(route,True)
        chosen=min(arms[route],key=rank)
    ev=audit(chosen,w["iid"],w["iy"],w["ch"],w["cy"],w["sigma"])
    work+=chosen["n"]*(len(w["iid"])+len(w["ch"]))
    paid_labels=ntrain+nsel+len(w["ry"])+len(w["iy"])+len(w["cy"])
    elapsed=time.process_time()-start
    rec=dict(route=route,chosen_arm=chosen["arm"],memory_available=int(bool(archive)),
             scout_memory_expression=scout.get("memory",{}).get("s"),
             scout_scratch_expression=scout.get("scratch",{}).get("s"),
             scout_memory_selection_mse=sr.get("memory"),scout_scratch_selection_mse=sr.get("scratch"),
             scout_memory_route_mse=rr.get("memory"),scout_scratch_route_mse=rr.get("scratch"),
             fits=len(history),memory_fits=len(arms["memory"]),scratch_fits=len(arms["scratch"]),
             paid_labels=paid_labels,train_labels=ntrain,selection_labels=nsel,routing_labels=len(w["ry"]),
             iid_labels=len(w["iy"]),challenge_labels=len(w["cy"]),
             chosen=chosen["s"],chosen_origin=chosen["origin"],chosen_mode=chosen["mode"],
             coefficient=";".join(map(str,chosen["c"])),selection_mse=chosen["mse"],
             retrieval_count=len(retrieval),retrieval=json.dumps(retrieval,separators=(",",":")),
             candidate_sequence_sha256=hashlib.sha256("\n".join(c["arm"]+":"+c["s"] for c in history).encode()).hexdigest(),
             feature_cost=work,process_seconds=elapsed,**ev)
    assert len(history)==nfits==len(seen)
    return chosen,scout,rec


def evaluate_block(split,block):
    real,sham,src,meta=source_archive(block)
    rows=[]
    for i in range(HORIZON):
        w=make_target(block,i);obs=observed(w)
        by={}
        for p in POLICIES:
            a=() if p=="always_empty" else (sham if p=="sham_router" else real)
            c,scout,rec=search(obs,block*1000+i+500,p,a)
            charged=p!="always_empty"
            rec.update(amortized_source_labels=meta["source_labels"]/HORIZON if charged else 0,
                       amortized_source_fits=meta["source_fits"]/HORIZON if charged else 0,
                       total_labels=rec["paid_labels"]+(meta["source_labels"]/HORIZON if charged else 0),
                       total_fits=rec["fits"]+(meta["source_fits"]/HORIZON if charged else 0),
                       total_feature_cost=rec["feature_cost"]+(meta["source_feature_cost"]/HORIZON if charged else 0),
                       total_process_seconds=rec["process_seconds"]+(meta["source_process_seconds"]/HORIZON if charged else 0),
                       archive_size=len(a))
            assert rec["total_labels"]==TARGET_LABELS+EXTRA_LABELS
            assert rec["total_fits"]==TARGET_FITS+EXTRA_FITS
            outcome=truth_outcome(c,w,a)
            # Evaluator-only diagnostics: no scout or full-policy test error is exposed to search.
            mem=truth_outcome(scout["memory"],w,a)["nrmse"] if "memory" in scout else None
            scratch=truth_outcome(scout["scratch"],w,a)["nrmse"] if "scratch" in scout else None
            route_regret=None
            if p in ("router","sham_router"):
                route_regret=(mem if rec["route"]=="memory" else scratch)-min(mem,scratch)
            by[p]=dict(split=split,seed=block,episode=i,family=w["family"],
                       alpha=w["alpha"],stress=int(w["family"]=="rational_stress"),
                       known=int(w["family"] in KNOWN),noise=w["sigma"],policy=p,
                       **rec,**outcome,scout_memory_nrmse=mem,scout_scratch_nrmse=scratch,
                       scout_route_regret=route_regret)
        oracle=min(by["always_empty"]["nrmse"],by["always_memory"]["nrmse"])
        for p,r in by.items():
            r["full_control_oracle_nrmse"]=oracle
            r["vs_full_control_oracle_nrmse"]=r["nrmse"]-oracle
            rows.append(r)
    return rows,src,meta


def summarize_policy(rs):
    def group_metrics(g):
        accepted=[r for r in g if r["accepted"]]
        return dict(n=len(g),mean_nrmse=mean(r["nrmse"] for r in g),
                    exact=sum(r["structural"] for r in g),semantic=sum(r["semantic"] for r in g),
                    accepted=len(accepted),wrong=sum(not r["correct"] for r in accepted),
                    memory_route=sum(r["route"]=="memory" for r in g),
                    source_reuse=sum(r["reuse"] for r in g),
                    chosen_from_archive=sum(bool(r["chosen_origin"]) for r in g),
                    mean_oracle_gap=mean(r["vs_full_control_oracle_nrmse"] for r in g),
                    oracle_nrmse=mean(r["full_control_oracle_nrmse"] for r in g),
                    mean_scout_route_regret=mean(r["scout_route_regret"] for r in g)
                        if all(r["scout_route_regret"] is not None for r in g) else None)
    ac=[r for r in rs if r["accepted"]];known=[r for r in rs if r["known"]]
    stress=[r for r in rs if r["stress"]]
    supported_rel=[r for r in rs if r["family"].startswith("related")]
    eval_group=[r for r in rs if not r["stress"]]
    blocks=sorted({r["seed"] for r in rs})
    pairs=np.array([[sum(r["accepted"] and not r["correct"] for r in rs if r["seed"]==s),
                    sum(r["accepted"] for r in rs if r["seed"]==s)] for s in blocks])
    rng=np.random.default_rng(270028)
    boot=pairs[rng.integers(0,len(blocks),(10000,len(blocks)))].sum(axis=1)
    risk=np.divide(boot[:,0],boot[:,1],out=np.ones(len(boot)),where=boot[:,1]>0)
    wrong=sum(not r["correct"] for r in ac)
    return dict(**group_metrics(rs),nonstress_nrmse=mean(r["nrmse"] for r in eval_group),
                related_nrmse=mean(r["nrmse"] for r in supported_rel),
                risk=wrong/len(ac) if ac else None,risk_upper95_descriptive=float(np.quantile(risk,.95)),
                known_coverage=mean(r["accepted"] for r in known),
                stress_reject=mean(not r["accepted"] for r in stress),
                families={f:group_metrics([r for r in rs if r["family"]==f]) for f in FAMILIES},
                mean_total_labels=mean(r["total_labels"] for r in rs),
                mean_total_fits=mean(r["total_fits"] for r in rs),
                mean_total_feature_cost=mean(r["total_feature_cost"] for r in rs),
                mean_total_process_seconds=mean(r["total_process_seconds"] for r in rs))


def compare(rs,baseline,group):
    ids=sorted({r["seed"] for r in rs})
    a=np.array([[mean(r["nrmse"] for r in rs if r["seed"]==s and r["policy"]==p and group(r))
                 for p in (PRIMARY,baseline)] for s in ids])
    rng=np.random.default_rng(270029)
    boot=a[rng.integers(0,len(ids),(10000,len(ids)))].mean(axis=1)
    avg=a.mean(axis=0)
    pct=100*(1-boot[:,0]/np.maximum(1e-15,boot[:,1]))
    return dict(reduction_pct=float(100*(1-avg[0]/avg[1])),
                interval95_pct=[float(v) for v in np.quantile(pct,[.025,.975])],blocks=len(ids))


def summary(rows,src,archives):
    out={split:{p:summarize_policy([r for r in rows if r["split"]==split and r["policy"]==p]) for p in POLICIES}
         for split in SPLITS}
    controls=[p for p in POLICIES if p!=PRIMARY]
    baseline=min(controls,key=lambda p:(out["development"][p]["nonstress_nrmse"],p))
    ev=out["evaluation"];a,b,em,mem=ev[PRIMARY],ev[baseline],ev["always_empty"],ev["always_memory"]
    rr=[r for r in rows if r["split"]=="evaluation"]
    comps={p:compare(rr,p,lambda r:not r["stress"]) for p in controls}
    related_vs_empty=compare(rr,"always_empty",lambda r:r["family"].startswith("related"))
    perf=comps[baseline]["reduction_pct"]>=5 and comps[baseline]["interval95_pct"][0]>0
    relevance=(related_vs_empty["reduction_pct"]>=10 and a["related_nrmse"]<=1.05*mem["related_nrmse"]
               and all(a["families"][f]["mean_nrmse"]<=em["families"][f]["mean_nrmse"] for f in FAMILIES[:2])
               and all(a["families"][f]["mean_nrmse"]<=1.05*em["families"][f]["mean_nrmse"] for f in FAMILIES[2:4]))
    ver=(a["risk"] is not None and a["risk"]<=.05 and a["risk_upper95_descriptive"]<=.10
         and a["known_coverage"]>=.70 and a["stress_reject"]>=.80 and a["accepted"]>=20
         and all(a["families"][f]["accepted"]>=5 for f in KNOWN))
    budget=all(r["total_labels"]==126 and r["total_fits"]==64 for r in rows)
    # Every row is one virtual policy-world observation, not an independent sample.
    return dict(protocol="RRA-027",status="synthetic exploratory same-host; not independent replication",
                python=platform.python_version(),numpy=np.__version__,source_worlds=len(src),target_policy_rows=len(rows),
                source_accepted=sum(r["accepted"] for r in src),source_wrong=sum(r["accepted"] and not r["correct"] for r in src),
                archive_sizes=[len(m["memory"]) for m in archives],
                budget=dict(horizon=HORIZON,source_worlds_per_block=SOURCE_WORLDS,source_labels_per_world=SOURCE_LABELS,
                            source_fits_per_world=SOURCE_FITS,memory_online_labels=TARGET_LABELS,memory_online_fits=TARGET_FITS,
                            equal_total_labels=126,equal_total_fits=64),
                development_baseline=baseline,splits=out,comparisons_nonstress=comps,related_vs_empty=related_vs_empty,
                performance_pass=perf,relevance_pass=relevance,verification_pass=ver,budget_pass=budget,
                h27=perf and relevance and ver and budget)


def experiment27(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    rows=[];src=[];archives=[]
    for split,blocks in SPLITS.items():
        for block in blocks:
            r,s,m=evaluate_block(split,block);rows.extend(r);src.extend(s);archives.append(dict(split=split,**m))
            print(f"{split} block {block}: {len(m['memory'])} archive entries, {len(r)} target rows",flush=True)
    result=summary(rows,src,archives)
    write_csv(output/"worlds.csv.xz",rows)
    write_csv(output/"source_worlds.csv.xz",src)
    (output/"archives.json.xz").write_bytes(lzma.compress((json.dumps(archives,indent=2,allow_nan=False)+"\n").encode(),preset=6))
    (output/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result
