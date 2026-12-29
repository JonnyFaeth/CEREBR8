"""RRA-003: bounded parameterized macro induction and transfer."""
from collections import Counter
from itertools import product
from math import sqrt, fsum, isfinite
from random import Random
from dataclasses import dataclass
from time import perf_counter
from statistics import mean
import csv,json,platform
from pathlib import Path
from .rra import Observations
from .rra_synthesis import (X,UNARY,BINARY,combine,size,render,scalar,VectorWorkspace,
                           fit_vector,Synthesizer,enumerate_expr)
SEEDS=range(300,306)
POLICIES=("plain","archive","frozen","recursive")
BUDGET=2400
FOUNDATION={
 "f":lambda x:x*x+x,
 "g":lambda x:x*(x%5),
 "h":lambda x:x.bit_count()+x%7,
 "j":lambda x:x*x-x//3,
}
F=FOUNDATION
NOVEL={
 "f_div3":lambda x:F["f"](x//3),
 "g_div3":lambda x:F["g"](x//3),
 "h_square":lambda x:F["h"](x*x),
 "j_mod7":lambda x:F["j"](x%7),
 "f_plus_mod7":lambda x:F["f"](x)+x%7,
 "g_times_popcount":lambda x:F["g"](x)*x.bit_count(),
 "square_f_div3":lambda x:F["f"](x//3)**2,
 "f_of_g":lambda x:F["f"](F["g"](x)),
}
SECOND={
 "second_a":lambda x:NOVEL["f_div3"](x%7),
 "second_b":lambda x:NOVEL["g_div3"](x)+NOVEL["h_square"](x),
 "second_c":lambda x:NOVEL["f_of_g"](x//3),
 "second_d":lambda x:NOVEL["square_f_div3"](x)+x%5,
}


def substitute(expr,arg):
    if expr==X:return arg
    return combine(expr[0],*(substitute(c,arg) for c in expr[1:]))


def expand(expr,macros):
    if expr==X:return X
    args=tuple(expand(c,macros) for c in expr[1:])
    if expr[0].startswith("m") and expr[0][1:].isdigit():
        return substitute(macros[int(expr[0][1:])],args[0])
    return combine(expr[0],*args)


def surface_programs(nmacros,max_nodes=6):
    layers={1:[X]}
    yield X
    unary=tuple("m"+str(i) for i in range(nmacros))+tuple(UNARY)
    for k in range(2,max_nodes+1):
        done=set()
        layer=[]
        for op,c in product(unary,layers[k-1]):
            e=combine(op,c)
            if e not in done:done.add(e);layer.append(e);yield e
        for a in range(1,k-1):
            b=k-1-a
            for op,l,r in product(BINARY,layers[a],layers[b]):
                e=combine(op,l,r)
                if e not in done:done.add(e);layer.append(e);yield e
        layers[k]=layer


@dataclass(frozen=True)
class NoisyFit:
    expr:tuple
    a:float
    b:float
    den:int=1


def predict(fit,x):
    return (fit.a*scalar(fit.expr,x)+fit.b)/fit.den


def rmse(fit,pairs):
    try:return sqrt(mean((predict(fit,x)-y)**2 for x,y in pairs))
    except (OverflowError,ValueError):return float("inf")


def noisy_fit(expr,vec,n,labels):
    try:
        z=vec[:n]; ys=labels[:n]; m=mean(z); my=mean(ys)
        var=fsum((v-m)**2 for v in z)
        if not var or not isfinite(var):return None
        a=fsum((v-m)*(y-my) for v,y in zip(z,ys))/var
        b=my-a*m
        errors=[(a*v+b-y)**2 for v,y in zip(vec,labels)]
        if sqrt(mean(errors[:n]))<=2 and sqrt(mean(errors[n:]))<=2:
            return NoisyFit(expr,a,b)
    except (OverflowError,ValueError):pass
    return None


def outcome(fit,test,noisy):
    if not fit:return 0,None
    if not noisy:
        ok=int(all(fit.matches(x,y) for x,y in test))
        e=rmse(fit,test)
        return ok,e if isfinite(e) else None
    e=rmse(fit,test)
    return int(e<=1.5),e if isfinite(e) else None


def make_world(rng,phase,name):
    xs=rng.sample(range(64),28)+rng.sample(range(64,128),24)
    a=rng.choice((-5,-3,-2,-1,1,2,3,5));b=rng.randint(-20,20)
    f=F.get(name) or NOVEL.get(name) or SECOND.get(name) or (lambda x:x**7+13*x)
    if phase=="random":latent=[(x,rng.randint(-10**9,10**9)) for x in xs]
    else:latent=[(x,a*f(x)+b) for x in xs]
    observed=[(x,y+rng.gauss(0,.5) if phase=="noise" else y) for x,y in latent[:28]]
    return phase,name,Observations(tuple(observed[:16]),tuple(observed[16:])),tuple(latent[28:])


def foundation_worlds(seed):
    rng=Random(seed);names=list(F)*2;rng.shuffle(names)
    return [make_world(rng,"foundation",n) for n in names]


def promote(counts,macros,expr):
    counts[expr]+=1
    if len(macros)<8 and size(expr)>=4 and counts[expr]>=2 and expr not in macros:
        macros.append(expr)


def train_foundation(seed):
    solver=Synthesizer("scratch");roots=[];counts=Counter();macros=[];records=[]
    for phase,name,obs,test in foundation_worlds(seed):
        r=solver.solve(obs)
        ok,e=outcome(r.fit,test,False)
        if r.fit:
            root=r.fit.expr;roots.insert(0,root);roots=list(dict.fromkeys(roots))[:12]
            promote(counts,macros,root)
        records.append(dict(phase=phase,law=name,program=render(r.fit.expr) if r.fit else "",
            nodes=size(r.fit.expr) if r.fit else 0,macro_calls=0,attempts=r.attempts,
            ops=r.primitive_ops,elapsed_s=r.elapsed_s,accepted=int(bool(r.fit)),correct=ok,
            rmse=e,macros=len(macros)))
    return roots,counts,macros,records


class MacroSolver:
    def __init__(self,policy,roots,counts,macros):
        self.policy=policy
        self.roots=list(roots) if policy!="plain" else []
        self.counts=Counter(counts)
        self.macros=list(macros) if policy in ("frozen","recursive") else []
    def solve(self,obs,noisy=False,learn=True):
        begin=perf_counter();visible=obs.train+obs.validation
        ws=VectorWorkspace([x for x,_ in visible]);labels=tuple(y for _,y in visible)
        seen=set();fit=None;calls=0
        def propose():
            for e in self.roots:yield e,0
            for e in surface_programs(len(self.macros)):
                macro_calls=sum(1 for n in walk(e) if n[0].startswith("m") and n[0][1:].isdigit())
                yield expand(e,self.macros),macro_calls
        for expr,k in propose():
            if expr in seen or size(expr)>30:continue
            if len(seen)>=BUDGET:break
            seen.add(expr)
            vec=ws.vector(expr)
            fit=(noisy_fit if noisy else fit_vector)(expr,vec,len(obs.train),labels)
            if fit:
                calls=k;break
        if fit and learn and self.policy!="plain":
            self.roots=list(dict.fromkeys([fit.expr,*self.roots]))[:12]
            if self.policy=="recursive":promote(self.counts,self.macros,fit.expr)
        return fit,len(seen),ws.ops,calls,perf_counter()-begin


def walk(expr):
    yield expr
    for c in expr[1:]:yield from walk(c)


def rows3(seed):
    roots,counts,macros,foundation=train_foundation(seed)
    rng=Random(seed+10000); names=list(NOVEL);rng.shuffle(names)
    repeat=list(NOVEL);rng.shuffle(repeat)
    seq=[("first",n) for n in names]+[("repeat",n) for n in repeat]+[("second",n) for n in SECOND]
    seq += [("noise",n) for n in names[:4]]+[("random","random")]*4+[("ood","ood")]*4
    worlds=[make_world(rng,*s) for s in seq]
    rows=[];inventories={}
    for p in POLICIES:
        rows.extend(dict(seed=seed,policy=p,episode=i,**r) for i,r in enumerate(foundation))
        a=MacroSolver(p,roots,counts,macros)
        for i,(phase,name,obs,test) in enumerate(worlds,8):
            fit,tries,ops,calls,elapsed=a.solve(obs,phase=="noise",phase not in ("random","ood","noise"))
            ok,e=outcome(fit,test,phase=="noise")
            rows.append(dict(seed=seed,policy=p,episode=i,phase=phase,law=name,
                 program=render(fit.expr) if fit else "",nodes=size(fit.expr) if fit else 0,
                 macro_calls=calls,attempts=tries,ops=ops,elapsed_s=elapsed,
                 accepted=int(bool(fit)),correct=ok,rmse=e,macros=len(a.macros)))
        inventories[p]=[render(m) for m in a.macros]
    return rows,dict(seed=seed,foundation=[render(m) for m in macros],final=inventories)


def summarize3(rows):
    out={}
    for phase in ["foundation","first","repeat","second","noise","random","ood"]:
        out[phase]={}
        for p in POLICIES:
            r=[x for x in rows if x["phase"]==phase and x["policy"]==p]
            out[phase][p]=dict(worlds=len(r),accuracy=mean(x["correct"] for x in r),
              accept=sum(x["accepted"] for x in r),mean_ops=mean(x["ops"] for x in r),
              mean_attempts=mean(x["attempts"] for x in r),mean_ms=1000*mean(x["elapsed_s"] for x in r),
              macro_generated=sum(x["macro_calls"]>0 for x in r))
    a=out["first"]["recursive"];b=out["first"]["archive"]
    return dict(phases=out,h3=dict(accuracy=a["accuracy"],gain=a["accuracy"]-b["accuracy"],
        pass_gate=a["accuracy"]>=.8 and a["accuracy"]-b["accuracy"]>=.2))


def write_run(output,rows,result):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"worlds.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return result


def experiment3(output,seeds=SEEDS):
    batches=[rows3(s) for s in seeds]
    rows=[r for b,_ in batches for r in b]
    result=dict(protocol="RRA-003",seeds=list(seeds),python=platform.python_version(),
                platform=platform.platform(),status="synthetic; not independently validated",
                summary=summarize3(rows),macro_inventories=[m for _,m in batches])
    return write_run(output,rows,result)
