"""RRA-008: contextual delayed-feedback strategy selection."""
from collections import defaultdict,Counter
from math import sqrt,log
from random import Random
from statistics import mean
from time import perf_counter
import platform,json
from .rra_continuous import make_system,execute
from .rra_abstraction import write_run
SEEDS=tuple(range(800,806))
ACTIONS=("random","sampled","full","sparse")
POLICIES=(*ACTIONS,"frozen","adaptive")
PENALTY=20000;DELAY=3

class Bandit:
    def __init__(self,frozen=False):
        self.frozen=frozen
        self.stats=defaultdict(lambda:defaultdict(lambda:[0,0.]))
        self.pending=defaultdict(Counter)
        self.queue=[]
    def advance(self,i,cal):
        processed=0;keep=[]
        for due,ctx,a,loss in self.queue:
            if due>i:keep.append((due,ctx,a,loss));continue
            self.pending[ctx][a]-=1
            if cal or not self.frozen:
                s=self.stats[ctx][a];s[0]+=1;s[1]+=loss;processed+=1
        self.queue=keep
        return processed
    def choose(self,ctx,cal):
        S=self.stats[ctx];P=self.pending[ctx]
        if self.frozen and not cal:
            return min(ACTIONS,key=lambda a:S[a][1]/S[a][0] if S[a][0] else float("inf"))
        untried=[a for a in ACTIONS if S[a][0]+P[a]==0]
        if untried:return untried[0]
        completed=sum(S[a][0] for a in ACTIONS)
        available=[a for a in ACTIONS if S[a][0]]
        if not available:return min(ACTIONS,key=lambda a:P[a])
        return min(available,key=lambda a:S[a][1]/(PENALTY*S[a][0])-.20*sqrt(log(1+completed)/S[a][0]))
    def submit(self,i,ctx,a,loss,cal):
        if cal or not self.frozen:
            self.queue.append((i+DELAY,ctx,a,loss));self.pending[ctx][a]+=1
    def snapshot(self,ctx):
        return json.dumps({a:{"delivered":self.stats[ctx][a][0],"pending":self.pending[ctx][a]} for a in ACTIONS},separators=(",",":"))

def tasks8(seed):
    rng=Random(seed);contexts=[(p,s) for p in (1,1000) for s in (.02,.12) for _ in range(12)];rng.shuffle(contexts)
    prices=[1]*72+[1000]*24;noises=[.12]*72+[.02]*24;rng.shuffle(prices);rng.shuffle(noises)
    allctx=contexts+list(zip(prices,noises));out=[]
    for i,(price,sigma) in enumerate(allctx):
        cal=i<48
        kind=rng.choice(("linear","quadratic","controlled")) if cal or (i-48)%5 else rng.choice(("cubic","tanh"))
        out.append(("calibration" if cal else "evaluation",price,make_system(rng,kind,sigma)))
    return out
def rows8(seed):
    stream=tasks8(seed);rows=[]
    for p in POLICIES:
        bandit=Bandit(p=="frozen") if p in ("adaptive","frozen") else None
        for i,(phase,price,s) in enumerate(stream):
            begin=perf_counter();cal=phase=="calibration";ctx=(price,s.sigma)
            delivered=bandit.advance(i,cal) if bandit else 0
            action=bandit.choose(ctx,cal) if bandit else p
            before=bandit.snapshot(ctx) if bandit else "{}"
            r=execute(s,action,seed*1000+i)
            overhead=(len(ACTIONS)+delivered) if bandit else 0
            cost=r["work"]+price*r["observations"]+overhead
            loss=cost+PENALTY*(not r["gate"])
            # Only acquired-resource cost and validation outcome enter the learner.
            if bandit:bandit.submit(i,ctx,action,loss,cal)
            rows.append(dict(seed=seed,episode=i,phase=phase,policy=p,action=action,price=price,
               sigma=s.sigma,kind=s.kind,stress=int(s.kind in ("cubic","tanh")),
               actual_cost=cost,penalized_cost=loss,selector_overhead=overhead,delivered=delivered,
               feedback_state=before,**{k:v for k,v in r.items() if k!="elapsed_s"},elapsed_s=perf_counter()-begin))
    return rows
def metrics8(rs):
    return dict(n=len(rs),accuracy=mean(r["correct"] for r in rs),mean_cost=mean(r["actual_cost"] for r in rs),
        mean_loss=mean(r["penalized_cost"] for r in rs),total_loss=sum(r["penalized_cost"] for r in rs),
        coverage=mean(r["gate"] for r in rs),wrong_accepted=sum(r["gate"] and not r["correct"] for r in rs),
        actions=dict(Counter(r["action"] for r in rs)))
def summarize8(rows):
    out={}
    for p in POLICIES:
        rs=[r for r in rows if r["policy"]==p];ev=[r for r in rs if r["phase"]=="evaluation"]
        out[p]={"calibration":metrics8([r for r in rs if r["phase"]=="calibration"]),
                "evaluation":metrics8(ev),"all":metrics8(rs),"stress":metrics8([r for r in ev if r["stress"]]),
                "context":{f"{price}/{sigma}":metrics8([r for r in ev if r["price"]==price and r["sigma"]==sigma]) for price in (1,1000) for sigma in (.02,.12) if any(r["price"]==price and r["sigma"]==sigma for r in ev)}}
    best=min(ACTIONS,key=lambda a:out[a]["evaluation"]["mean_loss"])
    a,b,f=[out[p]["evaluation"] for p in ("adaptive",best,"frozen")]
    red=1-a["mean_loss"]/b["mean_loss"];fr=1-a["mean_loss"]/f["mean_loss"]
    delta=a["accuracy"]-b["accuracy"];fd=a["accuracy"]-f["accuracy"]
    total=out["adaptive"]["all"]["total_loss"]<=min(out[p]["all"]["total_loss"] for p in ACTIONS)
    return dict(policies=out,h8=dict(best_fixed=best,cost_reduction=red,frozen_cost_reduction=fr,
      accuracy_delta=delta,frozen_accuracy_delta=fd,all_stream_noninferior=total,
      pass_gate=red>=.10 and fr>=.10 and delta>=-.02 and fd>=-.02 and total))
def experiment8(output,seeds=SEEDS):
    rows=[r for s in seeds for r in rows8(s)]
    return write_run(output,rows,dict(protocol="RRA-008",seeds=list(seeds),python=platform.python_version(),summary=summarize8(rows)))
