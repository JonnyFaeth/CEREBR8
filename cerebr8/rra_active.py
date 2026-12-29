"""RRA-004: learn a finite controlled dynamical system with active observations."""
from dataclasses import dataclass
from collections import Counter
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter
import platform,json
from .rra_abstraction import train_foundation,write_run,FOUNDATION
from .rra_synthesis import scalar,render
N=31
DOMAIN=tuple(product(range(N),range(3)))
INDEX={p:i for i,p in enumerate(DOMAIN)}
INITIAL=(0,0)
POOL=tuple((x,u) for x in range(20) for u in range(2) if (x,u)!=INITIAL)
VALIDATION=((20,0),(21,1))
HELDOUT=tuple(p for p in DOMAIN if (p[0]>=22 or p[1]==2) and p not in VALIDATION)
SEEDS=range(400,406)
POLICIES=("random","passive","sampled","full","plain_full")
PRIMITIVES={"x":lambda x:x,"square":lambda x:x*x,
            "mod5":lambda x:x%5,"popcount":lambda x:x.bit_count()}
MACRO_TRUTH={**FOUNDATION,**{k+"_div3":(lambda x,f=f:f(x//3)) for k,f in FOUNDATION.items()}}

@dataclass
class Catalog:
    labels:list
    predictions:list
    setup_ops:int
    macro_names:list


def make_catalog(seed,expanded=True):
    _,_,macros,_=train_foundation(seed)
    features=list(PRIMITIVES.items())
    if expanded:
        for expr in macros:
            # Fix affine sign/origin convention using model evaluations only.
            origin=scalar(expr,0)
            direction=next((scalar(expr,x)-origin for x in range(1,N) if scalar(expr,x)!=origin),1)
            sign=1 if direction>0 else -1
            f=lambda x,e=expr,o=origin,s=sign:s*(scalar(e,x)-o)
            features.append((render(expr),f))
            features.append((render(expr)+"(div3)",lambda x,f=f:f(x//3)))
    tables={};ops=0
    for name,f in features:
        z=[f(x) for x in range(N)]
        for a,b,c in product((1,2),range(3),(0,1)):
            table=tuple((a*z[x]+b+c*u)%N for x,u in DOMAIN)
            ops+=len(table)
            tables.setdefault(table,f"{a}*{name}+{b}+{c}u mod31")
    return Catalog(list(tables.values()),list(tables.keys()),ops,[render(m) for m in macros] if expanded else [])

@dataclass(frozen=True)
class System:
    family:str
    kind:str
    table:tuple
    test:tuple
    trajectories:tuple


def make_system(rng,kind="primitive"):
    if kind=="random":
        name="random";table=tuple(rng.randrange(N) for _ in DOMAIN)
    elif kind=="ood":
        name="x7_plus_13x";table=tuple((x**7+13*x+u)%N for x,u in DOMAIN)
    else:
        source=PRIMITIVES if kind=="primitive" else MACRO_TRUTH
        name=rng.choice(list(source));f=source[name]
        a,b,c=rng.choice((1,2)),rng.randrange(3),rng.randrange(2)
        table=tuple((a*f(x)+b+c*u)%N for x,u in DOMAIN)
    test=tuple(rng.sample(HELDOUT,24))
    trajectories=tuple((x,tuple(rng.randrange(3) for _ in range(6))) for x in (24,27,30))
    return System(name,kind,table,test,trajectories)


def evaluate(model,system):
    if model is None:return 0,0
    transitions=int(all(model[INDEX[p]]==system.table[INDEX[p]] for p in system.test))
    trajectories=True
    for start,controls in system.trajectories:
        m=t=start
        for u in controls:
            m=model[INDEX[(m,u)]];t=system.table[INDEX[(t,u)]]
            trajectories=trajectories and m==t
    return transitions,int(trajectories)


def solve(catalog,observe,strategy,seed):
    """Solver receives only an observation callback; held-out evaluator separate."""
    begin=perf_counter();rng=Random(seed)
    remaining=list(range(len(catalog.predictions)));ops=0;queried=[]
    def acquire(p,filter_models=True):
        nonlocal remaining,ops
        y=observe(p);queried.append((p[0],p[1],y))
        if filter_models:
            ops+=len(remaining);j=INDEX[p]
            remaining=[k for k in remaining if catalog.predictions[k][j]==y]
        return y
    acquire(INITIAL)
    options=list(POOL)
    for step in range(4):
        if len(remaining)<=1:break
        if strategy=="random":p=rng.choice(options)
        elif strategy=="passive":p=options[0]
        else:
            sample=remaining if strategy=="full" else rng.sample(remaining,min(8,len(remaining)))
            scores=[]
            for p0 in options:
                j=INDEX[p0]
                buckets=Counter(catalog.predictions[k][j] for k in sample)
                ops+=len(sample)
                scores.append((sum(n*n for n in buckets.values()),p0))
            p=min(scores)[1]
        options.remove(p);acquire(p)
    chosen=None
    if len(remaining)==1:
        k=remaining[0];valid=True
        for p in VALIDATION:
            y=acquire(p,False);ops+=1
            valid=valid and catalog.predictions[k][INDEX[p]]==y
        if valid:chosen=k
    return dict(chosen=chosen,queries=len(queried),ops=ops,survivors=len(remaining),
                observations=json.dumps(queried,separators=(",",":")),
                gate=int(chosen is not None),elapsed_s=perf_counter()-begin)


def world_rows(seed):
    catalogs={"full":make_catalog(seed,True),"plain":make_catalog(seed,False)}
    rng=Random(seed+12300)
    kinds=["primitive"]*12+["macro"]*12;rng.shuffle(kinds)
    systems=[make_system(rng,k) for k in kinds+["random"]*4+["ood"]*4]
    rows=[]
    for p in POLICIES:
        cat=catalogs["plain" if p=="plain_full" else "full"]
        for i,s in enumerate(systems):
            r=solve(cat,lambda q,s=s:s.table[INDEX[q]],"full" if p=="plain_full" else p,seed*1000+i)
            m=cat.predictions[r["chosen"]] if r["chosen"] is not None else None
            tr,roll=evaluate(m,s)
            rows.append(dict(seed=seed,episode=i,policy=p,kind=s.kind,law=s.family,
               catalog_size=len(cat.predictions),model=cat.labels[r["chosen"]] if r["chosen"] is not None else "",
               transition_correct=tr,trajectory_correct=roll,correct=int(tr and roll),
               **{k:v for k,v in r.items() if k!="chosen"}))
    meta=dict(seed=seed,macros=catalogs["full"].macro_names,
        full_catalog=len(catalogs["full"].predictions),plain_catalog=len(catalogs["plain"].predictions),
        full_setup_pred_evals=catalogs["full"].setup_ops,plain_setup_pred_evals=catalogs["plain"].setup_ops)
    return rows,meta


def summarize4(rows):
    out={}
    for kind in ("in_catalog","primitive","macro","random","ood"):
        out[kind]={}
        for p in POLICIES:
            rs=[r for r in rows if r["policy"]==p and (r["kind"] in ("primitive","macro") if kind=="in_catalog" else r["kind"]==kind)]
            out[kind][p]=dict(worlds=len(rs),accuracy=mean(r["correct"] for r in rs),
                 accept=sum(r["gate"] for r in rs),mean_queries=mean(r["queries"] for r in rs),
                 mean_ops=mean(r["ops"] for r in rs),mean_ms=1000*mean(r["elapsed_s"] for r in rs))
    a=out["in_catalog"]["full"];b=out["in_catalog"]["random"]
    gain=a["accuracy"]-b["accuracy"];red=1-a["mean_queries"]/b["mean_queries"]
    return dict(groups=out,h4=dict(accuracy=a["accuracy"],gain=gain,query_reduction=red,
         pass_gate=a["accuracy"]>=.9 and (gain>=.15 or (red>=.2 and gain>=-.01))))


def experiment4(output,seeds=SEEDS):
    batches=[world_rows(s) for s in seeds]
    rows=[r for b,_ in batches for r in b]
    result=dict(protocol="RRA-004",seeds=list(seeds),python=platform.python_version(),
       platform=platform.platform(),status="synthetic; not independently validated",
       summary=summarize4(rows),catalogs=[m for _,m in batches])
    return write_run(output,rows,result)
