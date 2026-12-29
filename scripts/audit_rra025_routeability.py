"""Retrospective paired routeability diagnostic of already-fitted RRA-025 models.
No new fitting, tuning, or use as prospective evaluation. Double-budget diagnostic.
"""
import argparse, csv, json, lzma
from pathlib import Path
from statistics import mean
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=ROOT/"experiments/rra_consolidation/retrospective_routeability_025.json")
    args=p.parse_args()
    rows=list(csv.DictReader(lzma.open(ROOT/"experiments/rra/rra025/worlds.csv.xz","rt")))
    pairs={}
    for r in rows:
        if r["split"]=="evaluation" and r["policy"] in ("memory_disagreement","empty_disagreement"):
            pairs.setdefault((int(r["seed"]),int(r["episode"])),{})[r["policy"].split("_")[0]]=r
    assert len(pairs)==256 and all(set(x)=={"memory","empty"} for x in pairs.values())
    def n(r):return float(r["nrmse"])
    def pick(pair,name):
        if name in ("memory","empty"):return name
        field={"oracle":"nrmse","selection":"selection_mse","challenge":"challenge_rmse","gate":"gate_score"}[name]
        return min(("empty","memory"),key=lambda x:(float(pair[x][field]),x))
    def score(ps):
        out={"n":len(ps),"actual_memory_better":sum(n(x["memory"])<n(x["empty"]) for x in ps),
             "ties":sum(n(x["memory"])==n(x["empty"]) for x in ps),"policies":{}}
        for name in ("empty","memory","oracle","selection","challenge","gate"):
            choices=[pick(x,name) for x in ps]
            chosen=[x[c] for x,c in zip(ps,choices)]
            out["policies"][name]=dict(mean_nrmse=mean(map(n,chosen)),memory_choices=choices.count("memory"),
                regret_vs_unattainable_oracle=mean(n(r)-min(n(x["memory"]),n(x["empty"])) for x,r in zip(ps,chosen)),
                agreements_with_oracle=sum(c==pick(x,"oracle") for x,c in zip(ps,choices)))
        return out
    groups={"all":list(pairs.values()),"related":[x for x in pairs.values() if x["memory"]["family"].startswith("related")],
            **{k:[x for x in pairs.values() if x["memory"]["family"]==k] for k in sorted({x["memory"]["family"] for x in pairs.values()})}}
    result={"status":"retrospective double-model diagnostic; no new fitting, no equal-budget router, no causal claims",
            "resource_note":"Both full 025 searches already exist (nominal combined budgets 252 labels/128 fits per target at fixed horizon, possible shared observations not reconciled). Oracle uses hidden evaluator truth and is unattainable. Observed score choices use separately acquired selection/gate observations, so diagnostic and not identical acquisition sets.",
            "data_sha256":__import__("hashlib").sha256((ROOT/"experiments/rra/rra025/worlds.csv.xz").read_bytes()).hexdigest(),
            "groups":{k:score(v) for k,v in groups.items()}}
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    for k,q in result["groups"].items():
        print(k,q["actual_memory_better"],"/",q["n"],{m:round(s["mean_nrmse"],4) for m,s in q["policies"].items()})
if __name__=="__main__":main()
