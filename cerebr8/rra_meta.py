"""RRA-005: context-conditioned, evidence-gated strategy selection."""
from collections import defaultdict,Counter
from random import Random
from statistics import mean
from time import perf_counter
import json,platform
from .rra_active import make_catalog,make_system,solve,evaluate,INDEX
from .rra_abstraction import write_run
SEEDS=range(500,506)
ACTIONS=("random","sampled","full")
POLICIES=(*ACTIONS,"frozen","adaptive")
ALPHA=.35
PENALTY=10000


class Selector:
    def __init__(self,frozen=False):
        self.frozen=frozen
        self.values=defaultdict(dict)
        self.visits=Counter()
    def choose(self,cost,calibration):
        self.visits[cost]+=1
        values=self.values[cost]
        learning=calibration or not self.frozen
        if learning:
            missing=[a for a in ACTIONS if a not in values]
            if missing:return missing[0]
            if self.visits[cost]%7==0:return ACTIONS[(self.visits[cost]//7-1)%len(ACTIONS)]
        return min(ACTIONS,key=lambda a:values.get(a,float("inf")))
    def update(self,cost,action,loss,calibration):
        if calibration or not self.frozen:
            vals=self.values[cost]
            vals[action]=ALPHA*loss+(1-ALPHA)*vals[action] if action in vals else loss
    def snapshot(self):
        return json.dumps({str(c):v for c,v in self.values.items()},sort_keys=True,separators=(",",":"))


def tasks(seed):
    rng=Random(seed+9100)
    cal=[(c,k) for c in (1,2000) for k in ("primitive","macro") for _ in range(6)]
    rng.shuffle(cal)
    costs=[1]*36+[2000]*12;kinds=["macro"]*36+["primitive"]*12
    rng.shuffle(costs);rng.shuffle(kinds)
    seq=[("calibration",c,k) for c,k in cal]+[("evaluation",c,k) for c,k in zip(costs,kinds)]
    return [(phase,c,make_system(rng,k)) for phase,c,k in seq]


def rows5(seed):
    cat=make_catalog(seed);stream=tasks(seed);rows=[]
    for p in POLICIES:
        selector=Selector(p=="frozen") if p in ("adaptive","frozen") else None
        for i,(phase,c,s) in enumerate(stream):
            begin=perf_counter();cal=phase=="calibration"
            action=selector.choose(c,cal) if selector else p
            before=selector.snapshot() if selector else "{}"
            r=solve(cat,lambda q,s=s:s.table[INDEX[q]],action,seed*1000+i)
            cost=r["ops"]+c*r["queries"];loss=cost+PENALTY*(not r["gate"])
            # Policy sees only validation gate and observed resource use, never test scores.
            if selector:selector.update(c,action,loss,cal)
            after=selector.snapshot() if selector else "{}"
            elapsed=perf_counter()-begin
            m=cat.predictions[r["chosen"]] if r["chosen"] is not None else None
            tr,roll=evaluate(m,s)
            rows.append(dict(seed=seed,episode=i,phase=phase,policy=p,
             context_cost=c,kind=s.kind,law=s.family,action=action,
             correct=int(tr and roll),transition_correct=tr,trajectory_correct=roll,
             actual_cost=cost,validation_loss=loss,estimates_before=before,
             estimates_after=after,model=cat.labels[r["chosen"]] if r["chosen"] is not None else "",
             **{k:v for k,v in r.items() if k not in ("chosen","elapsed_s")},elapsed_s=elapsed))
    return rows,dict(seed=seed,catalog=len(cat.predictions),setup_pred_evals=cat.setup_ops,macros=cat.macro_names)


def summarize5(rows):
    out={}
    for phase in ("calibration","evaluation"):
        out[phase]={}
        for p in POLICIES:
            rs=[r for r in rows if r["phase"]==phase and r["policy"]==p]
            out[phase][p]=dict(worlds=len(rs),accuracy=mean(r["correct"] for r in rs),
             accepted=sum(r["gate"] for r in rs),mean_cost=mean(r["actual_cost"] for r in rs),
             mean_validation_loss=mean(r["validation_loss"] for r in rs),
             mean_queries=mean(r["queries"] for r in rs),mean_ops=mean(r["ops"] for r in rs),
             mean_ms=1000*mean(r["elapsed_s"] for r in rs),
             actions=dict(Counter(r["action"] for r in rs)),
             context={str(c):dict(mean_cost=mean(r["actual_cost"] for r in rs if r["context_cost"]==c),
                 accuracy=mean(r["correct"] for r in rs if r["context_cost"]==c),
                 actions=dict(Counter(r["action"] for r in rs if r["context_cost"]==c))) for c in (1,2000)})
    t=out["evaluation"]
    best=min(ACTIONS,key=lambda a:t[a]["mean_cost"])
    a,b,f=t["adaptive"],t[best],t["frozen"]
    reduction=1-a["mean_cost"]/b["mean_cost"]
    delta=a["accuracy"]-b["accuracy"]
    frozen_reduction=1-a["mean_cost"]/f["mean_cost"]
    return dict(phases=out,h5=dict(best_fixed=best,actual_cost_reduction=reduction,
      accuracy_delta=delta,frozen_cost_reduction=frozen_reduction,
      frozen_accuracy_delta=a["accuracy"]-f["accuracy"],
      pass_gate=reduction>=.10 and delta>=-.01 and frozen_reduction>=0 and a["accuracy"]>=f["accuracy"]-.01))


def experiment5(output,seeds=SEEDS):
    batches=[rows5(s) for s in seeds];rows=[r for b,_ in batches for r in b]
    result=dict(protocol="RRA-005",seeds=list(seeds),python=platform.python_version(),
       platform=platform.platform(),status="synthetic; not independently validated",
       summary=summarize5(rows),catalogs=[m for _,m in batches])
    return write_run(output,rows,result)
