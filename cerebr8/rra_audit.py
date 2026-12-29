"""RRA-011: delayed independent audit, acceptance-aware cost and factorial shift."""
from collections import defaultdict,Counter
from itertools import product
from math import sqrt,log
from random import Random
from statistics import mean
from time import perf_counter
import platform
from .rra_verification import new_world,model10,evaluate10
from .rra_continuous import rmse,D
from .rra_abstraction import write_run
SEEDS=tuple(range(1100,1106))
ACTIONS=("random","sampled","full")
POLICIES=(*ACTIONS,"frozen","adaptive")
DELAYS=(1,3)
SHIFTS=(0,1)
PENALTY=20000

def decision_penalty(admit,success):
    return 20000*int(admit and not success)+5000*int(not admit and success)

class AuditSelector:
    def __init__(self,delay,frozen=False):
        self.delay=delay;self.frozen=frozen
        self.stats=defaultdict(lambda:defaultdict(lambda:[0,0.]))
        self.pending=defaultdict(Counter);self.queue=[]
    def advance(self,i,cal):
        retained=[];processed=0
        for due,ctx,action,loss in self.queue:
            if due>i:retained.append((due,ctx,action,loss));continue
            self.pending[ctx][action]-=1
            if cal or not self.frozen:
                s=self.stats[ctx][action];s[0]+=1;s[1]+=loss;processed+=1
        self.queue=retained
        return processed
    def choose(self,ctx,cal):
        stats=self.stats[ctx];pending=self.pending[ctx]
        if self.frozen and not cal:
            return min(ACTIONS,key=lambda a:stats[a][1]/stats[a][0] if stats[a][0] else float("inf"))
        missing=[a for a in ACTIONS if stats[a][0]+pending[a]==0]
        if missing:return missing[0]
        n=sum(stats[a][0] for a in ACTIONS)
        valid=[a for a in ACTIONS if stats[a][0]]
        if not valid:return min(ACTIONS,key=lambda a:pending[a])
        return min(valid,key=lambda a:stats[a][1]/(20000*stats[a][0])-.20*sqrt(log(1+n)/stats[a][0]))
    def submit(self,i,ctx,action,loss,cal):
        if cal or not self.frozen:
            self.queue.append((i+self.delay,ctx,action,loss));self.pending[ctx][action]+=1

def tasks11(seed,shift):
    # Same calibration worlds across shift conditions, same whole stream across delays.
    rng=Random(seed)
    cal=[(p,s) for p in (1,500) for s in (.02,.12) for _ in range(8)];rng.shuffle(cal)
    worlds=[]
    for i,(price,sigma) in enumerate(cal):
        kind=rng.choice(("sin","quartic")) if i%6==0 else rng.choice(("linear","quadratic","controlled"))
        worlds.append(("calibration",price,new_world(rng,kind,sigma)))
    prices=[500]* (36 if shift else 24)+[1]*(12 if shift else 24)
    sigmas=[.12]*(36 if shift else 24)+[.02]*(12 if shift else 24)
    rng.shuffle(prices);rng.shuffle(sigmas)
    for i,(price,sigma) in enumerate(zip(prices,sigmas)):
        kind=rng.choice(("cubic","tanh")) if i%(3 if shift else 6)==0 else rng.choice(("linear","quadratic","controlled"))
        worlds.append(("evaluation",price,new_world(rng,kind,sigma)))
    return worlds

def assess11(w,action,seed):
    s=w.system
    pred,r=model10(s.pool,lambda i:s.vals[i],s.validation,lambda i:s.val_y[i],s.sigma,action,seed)
    # The auditor is independent; only aggregated audit loss enters the delayed queue.
    audit_err=rmse([pred(q) for q in w.audit],w.audit_y)
    audit_pass=int(audit_err<=.15+s.sigma)
    good,der,roll=evaluate10(pred,s)
    return dict(gate=r["gate"],audit_pass=audit_pass,audit_rmse=audit_err,
        ungated_correct=good,der_rmse=der,roll_rmse=roll,val_rmse=r["val_rmse"],halfwidth=r["halfwidth"],
        work=r["work"]+12*D,observations=54,elapsed_s=r["elapsed_s"])

def rows11(seed):
    rows=[]
    for shift in SHIFTS:
        stream=tasks11(seed,shift)
        for delay in DELAYS:
            for p in POLICIES:
                selector=AuditSelector(delay,p=="frozen") if p in ("frozen","adaptive") else None
                for i,(phase,price,w) in enumerate(stream):
                    cal=phase=="calibration";ctx=(price,w.system.sigma)
                    delivered=selector.advance(i,cal) if selector else 0
                    action=selector.choose(ctx,cal) if selector else p
                    r=assess11(w,action,seed*1000+i)
                    overhead=(len(ACTIONS)+delivered) if selector else 0
                    cost=r["work"]+price*r["observations"]+overhead
                    audit_loss=cost+decision_penalty(r["gate"],r["audit_pass"])
                    true_loss=cost+decision_penalty(r["gate"],r["ungated_correct"])
                    if selector:selector.submit(i,ctx,action,audit_loss,cal)
                    rows.append(dict(seed=seed,shift=shift,delay=delay,episode=i,phase=phase,policy=p,
                      kind=w.system.kind,stress=int(w.system.kind in ("sin","quartic","cubic","tanh")),
                      price=price,sigma=w.system.sigma,action=action,actual_cost=cost,audit_loss=audit_loss,
                      evaluator_loss=true_loss,delivered=delivered,selector_overhead=overhead,
                      correct_accept=int(r["gate"] and r["ungated_correct"]),
                      wrong_accept=int(r["gate"] and not r["ungated_correct"]),
                      justified_reject=int(not r["gate"] and not r["ungated_correct"]),
                      wrong_reject=int(not r["gate"] and r["ungated_correct"]),
                      audit_mismatch=int(r["audit_pass"]!=r["ungated_correct"]),**r))
    return rows
def metrics11(rs):
    return dict(n=len(rs),loss=mean(r["evaluator_loss"] for r in rs),audit_loss=mean(r["audit_loss"] for r in rs),
      actual_cost=mean(r["actual_cost"] for r in rs),correct_accept=mean(r["correct_accept"] for r in rs),
      wrong_accept=mean(r["wrong_accept"] for r in rs),justified_reject=mean(r["justified_reject"] for r in rs),
      wrong_reject=mean(r["wrong_reject"] for r in rs),audit_mismatch=mean(r["audit_mismatch"] for r in rs),
      total_loss=sum(r["evaluator_loss"] for r in rs),actions=dict(Counter(r["action"] for r in rs)))
def summarize11(rows):
    o={};cells={}
    for p in POLICIES:
        rs=[r for r in rows if r["policy"]==p];ev=[r for r in rs if r["phase"]=="evaluation"]
        o[p]={"all":metrics11(rs),"calibration":metrics11([r for r in rs if r["phase"]=="calibration"]),
              "evaluation":metrics11(ev),"stress":metrics11([r for r in ev if r["stress"]])}
    for shift,delay in product(SHIFTS,DELAYS):
        c={p:metrics11([r for r in rows if r["phase"]=="evaluation" and r["shift"]==shift and r["delay"]==delay and r["policy"]==p]) for p in POLICIES}
        best=min(ACTIONS,key=lambda p:c[p]["loss"])
        cells[f"shift{shift}_delay{delay}"]=dict(policies=c,best_fixed=best,adaptive_relative_loss=c["adaptive"]["loss"]/c[best]["loss"]-1)
    best=min(ACTIONS,key=lambda p:o[p]["evaluation"]["loss"])
    a,b,f=[o[p]["evaluation"] for p in ("adaptive",best,"frozen")]
    red=1-a["loss"]/b["loss"];fr=1-a["loss"]/f["loss"]
    risk=a["wrong_accept"]-b["wrong_accept"];coverage=a["correct_accept"]-b["correct_accept"]
    all_ok=o["adaptive"]["all"]["total_loss"]<=min(o[p]["all"]["total_loss"] for p in ACTIONS)
    worst=max(c["adaptive_relative_loss"] for c in cells.values())
    return dict(policies=o,cells=cells,h11=dict(best_fixed=best,loss_reduction=red,frozen_loss_reduction=fr,wrong_accept_delta=risk,
        correct_accept_delta=coverage,all_stream_noninferior=all_ok,worst_cell_relative_loss=worst,
        pass_gate=red>=.05 and fr>=.05 and risk<=.02 and coverage>=-.02 and all_ok and worst<=.05))
def experiment11(output,seeds=SEEDS):
    rows=[r for s in seeds for r in rows11(s)]
    return write_run(output,rows,dict(protocol="RRA-011",seeds=list(seeds),python=platform.python_version(),summary=summarize11(rows)))
