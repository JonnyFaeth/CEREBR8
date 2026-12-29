"""RRA-013: fixed and variable-budget acquisition, prospective risk gate."""
from statistics import median
from pathlib import Path
import json,platform,tracemalloc
from .rra_challenge import worlds12,assess12,apply_gate,risk_metrics,qualifies
from .rra_abstraction import write_run
SPLITS={"development":tuple(range(1300,1304)),"calibration":tuple(range(1304,1308)),"evaluation":tuple(range(1308,1316))}
FIXED=("sampled6","sampled12","sampled18","sampled24","random18","full18")
TARGETS=(.035,.05,.065,.08,.10)
def name(t):return f"dynamic_{t}"
def config(p):
    if p.startswith("dynamic_"):return "sampled",24,float(p.split("_")[1])
    if p.startswith("sampled"):return "sampled",int(p[7:]),None
    return p[:-2],18,None
def one(w,p,seed,threshold,instrument=False):
    mode,budget,target=config(p)
    args=(w,mode,seed,budget,target)
    r=assess12(*args);peak=None
    if instrument:
        tracemalloc.start()
        try:
            replay=assess12(*args);_,peak=tracemalloc.get_traced_memory()
            assert {k:v for k,v in replay.items() if k!="elapsed_s"}=={k:v for k,v in r.items() if k!="elapsed_s"}
        finally:tracemalloc.stop()
    return dict(policy=p,threshold=threshold,peak_bytes=peak,**apply_gate(r,"challenge",threshold))
def rows13(split,seeds,policies,threshold,instrument):
    rows=[]
    for seed in seeds:
        for i,w in enumerate(worlds12(seed,split)):
            for p in policies:
                rows.append(dict(seed=seed,episode=i,split=split,**one(w,p,seed*1000+i,threshold,instrument and split=="evaluation" and seed==1308)))
    return rows
def h13(metrics,base):
    delta=metrics["correct_accept"]-base["correct_accept"];red=1-metrics["mean_observations"]/base["mean_observations"]
    work=metrics["mean_work"]-base["mean_work"]
    return dict(risk_qualified=qualifies(metrics),correct_accept_delta=delta,observation_reduction=red,work_delta=work,
        pass_gate=qualifies(metrics) and delta>=-.02 and red>=.10 and work<=0)
def select(dev):
    ref=risk_metrics([r for r in dev if r["policy"]=="sampled18"])
    m={t:risk_metrics([r for r in dev if r["policy"]==name(t)]) for t in TARGETS}
    good=[t for t in TARGETS if h13(m[t],ref)["pass_gate"]]
    fallback=[t for t in TARGETS if qualifies(m[t]) and m[t]["correct_accept"]-ref["correct_accept"]>=-.02]
    opts=good or fallback
    chosen=min(opts,key=lambda t:(m[t]["mean_observations"],m[t]["mean_work"],t)) if opts else min(TARGETS)
    return chosen,bool(good),{str(t):dict(metrics=m[t],gate=h13(m[t],ref)) for t in TARGETS}
def experiment13(output,prior_summary="experiments/rra/rra012/summary.json",splits=SPLITS,instrument=True):
    prior=json.loads(Path(prior_summary).read_text())["summary"]
    threshold=prior["thresholds"]["challenge"];prior_ok=prior["h12"]["pass_gate"]
    dev=rows13("development",splits["development"],(*FIXED,*(name(t) for t in TARGETS)),threshold,instrument=False)
    chosen,dev_ok,sweep=select(dev);p=name(chosen);rows=list(dev);out={}
    for split,seeds in splits.items():
        rs=dev if split=="development" else rows13(split,seeds,(*FIXED,p),threshold,instrument)
        if split!="development":rows.extend(rs)
        out[split]={}
        for pol in sorted({r["policy"] for r in rs}):
            qs=[r for r in rs if r["policy"]==pol]
            out[split][pol]=dict(**risk_metrics(qs),strata={f"stress{stress}_sigma{sigma}":risk_metrics([r for r in qs if r["stress"]==stress and r["sigma"]==sigma]) for stress in (0,1) for sigma in (.02,.12) if any(r["stress"]==stress and r["sigma"]==sigma for r in qs)})
    gates={s:h13(out[s][p],out[s]["sampled18"]) for s in out}
    summary=dict(chosen_target=chosen,challenge_threshold=threshold,development_eligible=dev_ok,dev_sweep=sweep,splits=out,
                 h13=dict(prior_h12_pass=prior_ok,pilot_only=not prior_ok,split_gates=gates,
                   pass_gate=prior_ok and dev_ok and all(g["pass_gate"] for g in gates.values())))
    return write_run(output,rows,dict(protocol="RRA-013",python=platform.python_version(),summary=summary))
