"""Independent RRA-002 synthetic law generator, evaluator and experiment log."""
from random import Random
from statistics import mean
from pathlib import Path
import csv
import json
import platform
from .rra import Adapter, Observations, bootstrap
from .rra_synthesis import Synthesizer, is_new_syntax, render, size

SEEDS=tuple(range(200,208))
POLICIES=("v0.1_fixed","scratch","frozen","adaptive")
# Ground truth is isolated in this evaluator module; independent scalar laws,
# not expressions imported by Synthesizer.
FOUNDATION={
    "identity":lambda x:x,"square":lambda x:x*x,"cube":lambda x:x*x*x,
    "mod5":lambda x:x%5,"mod7":lambda x:x%7,"div3":lambda x:x//3,
    "popcount":lambda x:x.bit_count(),
}
NOVEL={
    "square_plus_x":lambda x:x*x+x,
    "x_times_mod5":lambda x:x*(x%5),
    "popcount_plus_mod7":lambda x:x.bit_count()+x%7,
    "square_minus_div3":lambda x:x*x-x//3,
    "square_of_x_plus_mod5":lambda x:(x+x%5)**2,
    "mod7_square_div3":lambda x:((x//3)**2)%7,
    "div3_times_mod7":lambda x:(x//3)*(x%7),
    "mod5_popcount_plus_x":lambda x:(x.bit_count()+x)%5,
}


def world(rng,phase,family):
    xs=rng.sample(range(256),28)+rng.sample(range(256,1024),24)
    a=rng.choice((-5,-3,-2,-1,1,2,3,5))
    b=rng.randint(-20,20)
    if phase=="random":
        pairs=tuple((x,rng.randint(-10**9,10**9)) for x in xs)
    else:
        f=(FOUNDATION.get(family) or NOVEL.get(family) or
           (lambda x:x**7+13*x))
        pairs=tuple((x,a*f(x)+b) for x in xs)
    return phase,family,Observations(pairs[:16],pairs[16:28]),pairs[28:]


def stream(seed):
    rng=Random(seed)
    foundation=list(FOUNDATION)+[rng.choice(list(FOUNDATION)[1:])]
    rng.shuffle(foundation)
    first=list(NOVEL)
    rng.shuffle(first)
    sequence=[("foundation",f) for f in foundation]
    sequence.extend(("first_novel",f) for f in first)
    sequence.extend(("repeat_novel",rng.choice(list(NOVEL))) for _ in range(24))
    sequence.extend(("random","random") for _ in range(8))
    sequence.extend(("ood","x7_plus_13x") for _ in range(8))
    return [world(rng,*q) for q in sequence]


def run_seed(seed):
    worlds=stream(seed)
    rows=[]
    for policy in POLICIES:
        solver=Adapter("fixed",seed) if policy=="v0.1_fixed" else Synthesizer(policy)
        for i,(phase,family,data,test) in enumerate(worlds):
            learn=phase not in ("random","ood")
            if policy=="v0.1_fixed":
                fit,attempts,ops,elapsed=solver.solve(data,learn=learn)
                stage="fixed" if fit else "abstain"
                program=">".join(fit.representation) if fit else ""
                nodes=len(fit.representation)+1 if fit else 0
                novel=0
                archive_size=0
            else:
                result=solver.solve(data,learn=learn)
                fit,attempts,ops,elapsed=result.fit,result.attempts,result.primitive_ops,result.elapsed_s
                stage=result.stage
                program=render(fit.expr) if fit else ""
                nodes=size(fit.expr) if fit else 0
                novel=int(bool(fit and is_new_syntax(fit.expr)))
                archive_size=result.archive_size
            exact=int(bool(fit and all(fit.matches(x,y) for x,y in test)))
            rows.append(dict(seed=seed,episode=i,phase=phase,true_law=family,
                             policy=policy,program=program,nodes=nodes,
                             outside_v01_syntax=novel,stage=stage,accepted=int(fit is not None),
                             exact=exact,attempts=attempts,primitive_ops=ops,elapsed_s=elapsed,
                             archive_size=archive_size))
    return rows


def summarize(rows):
    phases={}
    for phase in ("foundation","first_novel","repeat_novel","random","ood"):
        block=[r for r in rows if r["phase"]==phase]
        table={}
        for p in POLICIES:
            rs=[r for r in block if r["policy"]==p]
            if not rs:
                continue
            table[p]=dict(worlds=len(rs),accuracy=mean(r["exact"] for r in rs),
                          accepted=sum(r["accepted"] for r in rs),
                          outside_v01_syntax=sum(r["outside_v01_syntax"] for r in rs),
                          mean_attempts=mean(r["attempts"] for r in rs),
                          mean_primitive_ops=mean(r["primitive_ops"] for r in rs),
                          mean_search_ms=1000*mean(r["elapsed_s"] for r in rs),
                          stages={stage:sum(r["stage"]==stage for r in rs) for stage in
                                  ("archive","compose","enumeration","fixed","abstain")})
        if table:
            phases[phase]=table
    n=phases["first_novel"]
    a,b,v=n["adaptive"],n["scratch"],n["v0.1_fixed"]
    reduction=1-a["mean_primitive_ops"]/b["mean_primitive_ops"]
    delta=a["accuracy"]-b["accuracy"]
    seed_relative=[]
    for seed in sorted({r["seed"] for r in rows}):
        selected=[r for r in rows if r["seed"]==seed and r["phase"]=="first_novel"]
        aa=mean(r["primitive_ops"] for r in selected if r["policy"]=="adaptive")
        bb=mean(r["primitive_ops"] for r in selected if r["policy"]=="scratch")
        seed_relative.append(1-aa/bb)
    return dict(phases=phases,
                h1_invention=dict(accuracy=a["accuracy"],v01_accuracy=v["accuracy"],
                                  gain=a["accuracy"]-v["accuracy"],
                                  pass_gate=a["accuracy"]>=.9 and a["accuracy"]-v["accuracy"]>=.20),
                h2_transfer=dict(op_reduction=reduction,accuracy_delta=delta,
                                 seed_mean_reduction=mean(seed_relative),
                                 seed_mean_bootstrap_95=bootstrap(seed_relative),
                                 pass_gate=reduction>=.2 and delta>=-.01))


def experiment2(output,seeds=SEEDS):
    rows=[r for seed in seeds for r in run_seed(seed)]
    result=dict(protocol="RRA-002 v0.2",seeds=list(seeds),machine=dict(
        python=platform.python_version(),platform=platform.platform()),
        status="synthetic; not independently validated",summary=summarize(rows))
    out=Path(output)
    out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    with (out/"worlds.csv").open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return result
