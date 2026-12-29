"""RRA-009: bounded retrieval/reset under held-out task shifts."""
from itertools import product
from random import Random
from statistics import mean,pstdev
from math import sqrt
from time import perf_counter
import tracemalloc,platform
from .rra_transfer import search,BUDGETS
from .rra_abstraction import FOUNDATION as F,write_run
from .rra_synthesis import render,size,scalar
SEEDS=tuple(range(900,908))
POLICIES=("scratch","frozen","recursive","reset","reverse")
RELATED={
 "r1":lambda x:F["f"](x%7)+x,
 "r2":lambda x:F["g"](x//3)+x%7,
 "r3":lambda x:F["h"](x%5)+x*x,
 "r4":lambda x:F["j"](x%5)*x,
 "r5":lambda x:F["f"](x//3)%7,
 "r6":lambda x:F["g"](x%7)//3,
}
SHIFT={
 "s1":lambda x:(x*x%7)*(x//3),
 "s2":lambda x:(x%5)**3+(x//3),
 "s3":lambda x:(x.bit_count()*x.bit_count())%7,
 "s4":lambda x:((x//3)%7)**3,
 "s5":lambda x:(x%5-x%7)**2,
 "s6":lambda x:(x*x+x%5)%7,
}
def plan_search(xs,ys,macros,budget,policy,cal):
    start=perf_counter()
    if cal or policy=="scratch":stages=(((),budget),)
    elif policy in ("frozen","recursive"):stages=((macros,budget),)
    elif policy=="reset":stages=((macros,budget//3),((),None))
    else:stages=(((),budget//3),(macros,None))
    fit=None;work=tries=0;stage=0;scale=max(1,pstdev(ys[:16]))
    for library,cap in stages:
        if fit or budget-work<=1:break
        stage+=1
        fit,w,t,_,scale=search(xs,ys,16,library,min(budget-work,cap or budget),False)
        work+=w;tries+=t
    return fit,work,tries,stage,scale,perf_counter()-start
def make_world(rng,phase,name,i):
    xs=rng.sample(range(64),28)+rng.sample(range(64,128),24)
    a=rng.choice((-3,-2,-1,1,2,3));b=rng.randint(-20,20)
    if phase=="calibration":f=F[name]
    elif phase=="related":f=RELATED[name]
    elif phase=="shift":f=SHIFT[name]
    elif name=="random":f=lambda x:rng.randint(-10000,10000)
    else:
        key=rng.randrange(1,2**31)
        f=lambda x:Random((key<<7)+x).randint(-10000,10000)
    latent=[a*f(x)+b for x in xs]
    noisy=phase in ("related","shift") and i%3==0
    sigma=.03*max(1,pstdev(latent[:16])) if noisy else 0
    ys=[y+rng.gauss(0,sigma) if noisy else y for y in latent[:28]]
    return xs[:28],ys,xs[28:],latent[28:],noisy

def rows9(seed,instrument=True):
    rng=Random(seed);cal=list(F)*2;rng.shuffle(cal)
    novel=[("related",n) for n in RELATED]+[("shift",n) for n in SHIFT];rng.shuffle(novel)
    seq=[("calibration",n) for n in cal]+novel+[("control",n) for n in ("random","hash","random","hash")]
    worlds=[make_world(rng,p,n,i) for i,(p,n) in enumerate(seq)]
    rows=[]
    for budget,policy in product(BUDGETS,POLICIES):
        macros=[]
        for i,((phase,name),(xs,ys,hx,hy,noisy)) in enumerate(zip(seq,worlds)):
            args=(xs,ys,tuple(macros),budget,policy,phase=="calibration")
            fit,w,t,stage,scale,secs=plan_search(*args)
            peak=None
            if instrument:
                tracemalloc.start()
                try:
                    repeat=plan_search(*args)
                    _,peak=tracemalloc.get_traced_memory()
                    assert repeat[:5]==(fit,w,t,stage,scale)
                finally:tracemalloc.stop()
            good=0;error=None;promoted=0
            if fit:
                expr,a,b,tr,va=fit
                if policy!="scratch" and (phase=="calibration" or policy=="recursive"):
                    w+=1
                    if size(expr)>=4 and expr not in macros and len(macros)<12:macros.append(expr);promoted=1
                try:
                    error=sqrt(mean(((a*scalar(expr,x)+b-y)/scale)**2 for x,y in zip(hx,hy)))
                    good=int(error<=.15)
                except (OverflowError,ValueError):pass
            rows.append(dict(seed=seed,episode=i,budget=budget,policy=policy,phase=phase,law=name,
                noisy=int(noisy),accepted=int(bool(fit)),correct=good,wrong_accept=int(bool(fit) and not good),
                work=w,candidates=t,stages=stage,library_size=len(macros),promoted=promoted,
                holdout_nrmse=error,program=render(fit[0]) if fit else "",elapsed_s=secs,peak_bytes=peak))
    return rows
def metrics(rows):
    acc=sum(r["accepted"] for r in rows)
    return dict(n=len(rows),accuracy=mean(r["correct"] for r in rows),coverage=mean(r["accepted"] for r in rows),
                wrong_accept=mean(r["wrong_accept"] for r in rows),conditional_accuracy=sum(r["correct"] for r in rows)/acc if acc else None,
                work=sum(r["work"] for r in rows),reset_fraction=mean(r["stages"]==2 for r in rows))
def summarize9(rows):
    o={}
    for b in BUDGETS:
        o[str(b)]={}
        for p in POLICIES:
            rs=[r for r in rows if r["budget"]==b and r["policy"]==p]
            nv=[r for r in rs if r["phase"] in ("related","shift")]
            o[str(b)][p]=dict(all=metrics(rs),novel=metrics(nv),related=metrics([r for r in nv if r["phase"]=="related"]),
                shift=metrics([r for r in nv if r["phase"]=="shift"]),controls=metrics([r for r in rs if r["phase"]=="control"]),
                novel_controls=metrics([r for r in rs if r["phase"]!="calibration"]),
                noisy=metrics([r for r in nv if r["noisy"]]),clean=metrics([r for r in nv if not r["noisy"]]))
    hi=o[str(BUDGETS[-1])];r=hi["reset"];s=hi["scratch"];f=hi["frozen"]
    ds=r["novel"]["accuracy"]-s["novel"]["accuracy"];df=r["novel"]["accuracy"]-f["novel"]["accuracy"]
    dw=r["all"]["work"]-s["all"]["work"];da=r["novel_controls"]["wrong_accept"]-s["novel_controls"]["wrong_accept"]
    return dict(budgets=o,h9=dict(delta_scratch=ds,delta_frozen=df,work_delta=dw,wrong_accept_delta=da,
         pass_gate=ds>=.05 and df>=.05 and dw<=0 and da<=0),
         seed_deltas={str(s):mean(r["correct"] for r in rows if r["seed"]==s and r["budget"]==BUDGETS[-1] and r["phase"] in ("related","shift") and r["policy"]=="reset")-mean(r["correct"] for r in rows if r["seed"]==s and r["budget"]==BUDGETS[-1] and r["phase"] in ("related","shift") and r["policy"]=="scratch") for s in sorted({r["seed"] for r in rows})})
def experiment9(output,seeds=SEEDS,instrument=True):
    rows=[r for s in seeds for r in rows9(s,instrument)]
    return write_run(output,rows,dict(protocol="RRA-009",seeds=list(seeds),python=platform.python_version(),summary=summarize9(rows)))
