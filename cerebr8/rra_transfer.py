"""RRA-006: prospective budgeted residual-guided symbolic search."""
from collections import Counter
from itertools import product,chain
from math import sqrt
from random import Random
from statistics import mean,pstdev
from time import perf_counter
import platform
from .rra_synthesis import X,UNARY,BINARY,combine,size,render,scalar
from .rra_abstraction import substitute,write_run,FOUNDATION
SEEDS=tuple(range(600,606))
BUDGETS=(40000,160000)
POLICIES=("size","scratch","frozen","recursive")
F=FOUNDATION
# Independently defined target functions, not passed into the search.
N={
 "a":lambda x:F["f"](x%5),
 "b":lambda x:F["g"](x%7),
 "c":lambda x:F["h"](x//3),
 "d":lambda x:F["j"](x//3),
 "e":lambda x:F["f"](x)+F["h"](x),
 "f":lambda x:F["g"](x)-F["j"](x),
}
L={**N,
 "g":lambda x:N["a"](x//3),
 "h":lambda x:N["b"](x%5),
 "i":lambda x:N["c"](x%7),
 "j":lambda x:N["d"](x%5),
 "k":lambda x:N["e"](x//3),
 "l":lambda x:N["f"](x%7),
}

def fit_line(vector,labels,n,scale):
    z=vector[:n]; y=labels[:n]; mz=mean(z);my=mean(y)
    den=sum((v-mz)**2 for v in z)
    if not den:return None
    a=sum((v-mz)*(t-my) for v,t in zip(z,y))/den;b=my-a*mz
    errors=[((a*v+b-t)/scale)**2 for v,t in zip(vector,labels)]
    return a,b,sqrt(mean(errors[:n])),sqrt(mean(errors[n:]))

def search(xs,ys,n,macros,budget,size_rank=False):
    start=perf_counter();scale=max(1,pstdev(ys[:n]))
    seen=set();work=0;tested=0;best=[];found=None;exhausted=False
    def trial(e):
        nonlocal work,tested,found,exhausted
        if work+1>=budget:exhausted=True;return
        work+=1
        k=size(e)
        if e in seen or k>28:return
        fee=len(xs)*(k+8)
        if work+fee>=budget:exhausted=True;return
        work+=fee;seen.add(e);tested+=1
        try:
            vector=[scalar(e,x) for x in xs]
            fit=fit_line(vector,ys,n,scale)
        except (OverflowError,ValueError):return
        if fit is None:return
        a,b,tr,va=fit
        if tr<=.08 and va<=.08:
            found=(e,a,b,tr,va);return
        key=(k,tr,e) if size_rank else (tr,k,e)
        best.append((key,e))
    trial(X)
    for m in macros:
        if found or exhausted:break
        trial(m)
    for _ in range(6):
        if found or exhausted:break
        beam=[e for _,e in sorted(best)[:16]]
        if not beam:beam=[X]
        # Global best retains small residuals but proposals expand each survivor.
        for e in beam:
            for candidate in chain((substitute(m,e) for m in macros),
                              (combine(op,e) for op in UNARY),
                              (combine(op,e,q) for q in [X,*beam] for op in BINARY),
                              (combine("sub",q,e) for q in [X,*beam])):
                trial(candidate)
                if found or exhausted:break
            if found or exhausted:break
    return found,work,tested,perf_counter()-start,scale

def make_world(rng,phase,name,i):
    xs=rng.sample(range(64),28)+rng.sample(range(64,128),24)
    f=F[name] if phase=="calibration" else L.get(name,lambda x:x**9+13*x)
    a=rng.choice((-3,-2,-1,1,2,3));b=rng.randint(-20,20)
    latent=[a*f(x)+b for x in xs] if name!="random" else [rng.randint(-10000,10000) for x in xs]
    noisy=phase=="novel" and i%3==0
    sigma=.03*max(1,pstdev(latent[:16])) if noisy else 0
    observed=[y+rng.gauss(0,sigma) if noisy else y for y in latent[:28]]
    encoded=i%2==1
    z=[3*x+7 if encoded else x for x in xs[:28]]
    decoded=[(v-7)//3 if encoded else v for v in z]
    return decoded,observed,xs[28:],latent[28:],encoded,noisy

def rows6(seed):
    rng=Random(seed);names=list(F)*2;rng.shuffle(names)
    seq=[("calibration",n) for n in names]+[("novel",n) for n in L]+[("control",n) for n in ("random","ood","random","ood")]
    worlds=[make_world(rng,p,n,i) for i,(p,n) in enumerate(seq)]
    rows=[]
    for budget,policy in product(BUDGETS,POLICIES):
        macros=[]
        for i,((phase,name),(xs,ys,hx,hy,encoded,noisy)) in enumerate(zip(seq,worlds)):
            fit,work,tested,elapsed,scale=search(xs,ys,16,macros,budget,policy=="size")
            voted=int(bool(fit));correct=0;error=None;promoted=0
            if fit:
                expr,a,b,tr,va=fit
                if policy=="recursive" or (policy=="frozen" and phase=="calibration"):
                    work+=1
                    if size(expr)>=4 and expr not in macros and len(macros)<12:
                        macros.append(expr);promoted=1
                try:error=sqrt(mean(((a*scalar(expr,x)+b-y)/scale)**2 for x,y in zip(hx,hy)));correct=int(error<=.15)
                except (OverflowError,ValueError):pass
            rows.append(dict(seed=seed,budget=budget,policy=policy,episode=i,phase=phase,law=name,
                encoded=int(encoded),noisy=int(noisy),work=work,candidates=tested,accepted=voted,
                correct=correct,false_accept=int(voted and not correct),holdout_nrmse=error,
                train_nrmse=fit[3] if fit else None,val_nrmse=fit[4] if fit else None,
                program=render(fit[0]) if fit else "",promoted=promoted,library_size=len(macros),elapsed_s=elapsed))
    return rows

def metrics(rs):
    return dict(n=len(rs),accuracy=mean(r["correct"] for r in rs),coverage=mean(r["accepted"] for r in rs),
                false_accept=mean(r["false_accept"] for r in rs),mean_work=mean(r["work"] for r in rs),
                total_work=sum(r["work"] for r in rs),promoted=sum(r["promoted"] for r in rs))
def summarize6(rows):
    out={}
    for b in BUDGETS:
        out[str(b)]={}
        for p in POLICIES:
            rs=[r for r in rows if r["budget"]==b and r["policy"]==p]
            out[str(b)][p]={phase:metrics([r for r in rs if r["phase"]==phase]) for phase in ("calibration","novel","control")}
            out[str(b)][p]["all"]=metrics(rs)
            out[str(b)][p]["strata"]={str(noise):metrics([r for r in rs if r["phase"]=="novel" and r["noisy"]==noise]) for noise in (0,1)}
    a=out[str(BUDGETS[-1])]["recursive"];f=out[str(BUDGETS[-1])]["frozen"]
    delta=a["novel"]["accuracy"]-f["novel"]["accuracy"]
    return dict(budgets=out,h6=dict(delta=delta,work_delta=a["all"]["total_work"]-f["all"]["total_work"],
       false_accept_delta=a["control"]["false_accept"]-f["control"]["false_accept"],
       pass_gate=delta>=.1 and a["all"]["total_work"]<=f["all"]["total_work"] and a["control"]["false_accept"]<=f["control"]["false_accept"]),
       seed_deltas={str(s):mean(r["correct"] for r in rows if r["seed"]==s and r["budget"]==BUDGETS[-1] and r["phase"]=="novel" and r["policy"]=="recursive")-mean(r["correct"] for r in rows if r["seed"]==s and r["budget"]==BUDGETS[-1] and r["phase"]=="novel" and r["policy"]=="frozen") for s in sorted({r["seed"] for r in rows})})
def experiment6(output,seeds=SEEDS):
    rows=[r for s in seeds for r in rows6(s)]
    return write_run(output,rows,dict(protocol="RRA-006",seeds=list(seeds),python=platform.python_version(),summary=summarize6(rows)))
