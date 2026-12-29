"""Recalculate archived 027–029 outcomes and audit resource/state invariants.
Descriptive independent calculation within the project, not independent replication.
"""
import argparse,csv,hashlib,io,json,math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from audit_rra_024_026 import read_bytes,records,yes,close,selective

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"experiments/rra"

def audit27():
    f=BASE/"rra027";rs=records(f);src=records(f,"source_worlds.csv")
    s=json.loads((f/"summary.json").read_text())
    assert len(rs)==1920 and len(src)==192
    assert len({(x["seed"],x["episode"],x["policy"]) for x in rs})==len(rs)
    assert all(int(x["paid_labels"])==84 and int(x["fits"])==64 for x in src)
    assert all(float(x["total_labels"])==126 and float(x["total_fits"])==64 for x in rs)
    assert all(int(x["memory_fits"])+int(x["scratch_fits"])==int(x["fits"]) for x in rs)
    # Recompute routing decision from paid scout scores, never evaluator truth.
    for x in rs:
        if x["policy"] in ("router","sham_router"):
            expected="memory" if yes(x["memory_available"]) and float(x["scout_memory_route_mse"])<=.95**2*float(x["scout_scratch_route_mse"]) and float(x["scout_memory_selection_mse"])<=1.10**2*float(x["scout_scratch_selection_mse"]) else "scratch"
            assert x["route"]==expected and x["chosen_arm"]==expected
    groups=defaultdict(list)
    for r in rs:groups[r["split"],r["seed"],r["policy"]].append(r)
    assert all(len(g)==32 and sum(float(r["total_labels"]) for r in g)==4032 and sum(float(r["total_fits"]) for r in g)==2048 for g in groups.values())
    out={}
    for split in ("development","evaluation"):
        out[split]={}
        for p in sorted({x["policy"] for x in rs}):
            a=[r for r in rs if r["split"]==split and r["policy"]==p]
            known=[r for r in a if yes(r["known"])]
            acc=[r for r in a if yes(r["accepted"])]
            d=dict(n=len(a),nonstress_nrmse=mean(float(r["nrmse"]) for r in a if not yes(r["stress"])),
                   related_nrmse=mean(float(r["nrmse"]) for r in a if r["family"].startswith("related")),
                   accepted=len(acc),wrong=sum(not yes(r["correct"]) for r in acc),known_coverage=mean(yes(r["accepted"]) for r in known),
                   stress_reject=mean(not yes(r["accepted"]) for r in a if yes(r["stress"])),
                   memory_routes=sum(r["route"]=="memory" for r in a),
                   families={k:dict(n=len(z),nrmse=mean(float(r["nrmse"]) for r in z),
                                   accepted=sum(yes(r["accepted"]) for r in z),memory_routes=sum(r["route"]=="memory" for r in z))
                             for k in sorted({r["family"] for r in a}) if (z:=[r for r in a if r["family"]==k])})
            q=s["splits"][split][p]
            assert all(close(d[k],q[k]) for k in ("nonstress_nrmse","related_nrmse","accepted","wrong","known_coverage","stress_reject"))
            out[split][p]=d
    comparator=min((p for p in out["development"] if p!="router"),key=lambda p:(out["development"][p]["nonstress_nrmse"],p))
    assert comparator==s["development_baseline"]
    return dict(rows=len(rs),source_rows=len(src),checks="raw normalized errors, coverage, routes from charged scout evidence, budget and comparator",comparator=comparator,stats=out)

def audit28():
    f=BASE/"rra028";rs=records(f,"runs.csv");s=json.loads((f/"summary.json").read_text())
    assert len(rs)==540 and len({(r["stage"],r["task"],r["fold"],r["model"],r["policy"]) for r in rs})==540
    for file,name in ((ROOT/"docs/rra/PROTOCOL_028.md","protocol_sha256"),(ROOT/"scripts/run_rra_028.py","runner_sha256"),
                      (ROOT/"data/external/rra028/manifest.json","source_manifest_sha256"),(ROOT/"scripts/run_rra_024.py","rra024_dependency_sha256")):
        assert hashlib.sha256(file.read_bytes()).hexdigest()==s[name]
    assert all(int(x["paid_labels"])==128 and int(x["acquired_labels"])==32 for x in rs)
    splits=json.loads((f/"splits.json").read_text())
    assert len(splits)==60
    for a in splits:
        i,sel,cal,pool,t=(set(a[k]) for k in ("initial","selection","calibration","pool","test"))
        sets=[i,sel,cal,pool]
        assert all(not x&y for n,x in enumerate(sets) for y in sets[n+1:])
        if a["stage"]!="measured":assert all(not t&x for x in sets)
        for q in a["queries"].values():assert len(q)==len(set(q))==32 and set(q)<=pool
    out={}
    for stage in ("development","new_derivative","measured"):
        out[stage]={}
        for p in sorted({r["policy"] for r in rs}):
            out[stage][p]={}
            for m in sorted({r["model"] for r in rs}):
                a=[r for r in rs if r["stage"]==stage and r["policy"]==p and r["model"]==m]
                fam={k:mean(float(r["ungated_nrmse"]) for r in a if r["family"]==k) for k in sorted({r["family"] for r in a})}
                acc=[r for r in a if yes(r["accepted"])]
                rank=sorted(a,key=lambda r:(float(r["gate_score"]),r["task"],int(r["fold"])))
                n=math.ceil(.7*len(a)); bad=sum(yes(r["bad"]) for r in acc)
                d=dict(n=len(a),macro_nrmse=mean(fam.values()),accepted=len(acc),accepted_bad=bad,coverage=len(acc)/len(a),
                       risk=bad/len(acc) if acc else None,catastrophic=sum(yes(r["catastrophic"]) for r in a),
                       supported=sum(yes(r["support_ok"]) for r in a),mean_test_d90=mean(float(r["test_d90"]) for r in a),
                       support_ceiling=mean(yes(r["possible_support"]) for r in a),
                       matched70_risk=sum(yes(r["bad"]) for r in rank[:n])/n)
                q=s["groups"][stage][p][m]
                assert all(close(d[k],q[k]) for k in ("macro_nrmse","accepted","accepted_bad","coverage","catastrophic","mean_test_d90","supported","support_ceiling"))
                assert d["risk"]==q["accepted_risk"] and close(d["matched70_risk"],q["matched_coverage"]["0.7"]["risk"])
                out[stage][p][m]=d
    comparator=min(("random","spacefill"),key=lambda p:(out["development"][p]["kernel"]["macro_nrmse"],p))
    assert comparator==s["development_selected_query"]
    return dict(rows=len(rs),splits=len(splits),checks="split/pool disjointness, query budget and indices, source/code hashes, risks and aggregate scores",comparator=comparator,stats=out)

def audit29():
    f=BASE/"rra029";raw=read_bytes(f,"worlds.csv");logs=read_bytes(f,"audit.jsonl")
    rs=list(csv.DictReader(io.StringIO(raw.decode())))
    s=json.loads((f/"summary.json").read_text())
    assert len(rs)==8640 and len({(r["split"],r["seed"],r["step"],r["condition"],r["policy"]) for r in rs})==len(rs)
    for b,k in ((raw,"worlds"),(logs,"audit")):
        assert hashlib.sha256(b).hexdigest()==s["files"][k]["raw_sha256"]
    prev={};matches={};transitions=0
    for r,line in zip(rs,io.BytesIO(logs),strict=True):
        a=json.loads(line);key=(r["split"],int(r["seed"]),r["condition"],r["policy"])
        assert (a["split"],a["seed"],a["condition"],a["policy"],a["step"])==(*key,int(r["step"]))
        assert r["labels"]=="84" and r["fits"]=="6" and a["chosen"]==r["chosen"] and a["prediction_locked"]
        assert len(a["observed_evidence"])==6 and len(a["before"]["active"])==len(a["after"]["active"])==3
        assert len(a["after"]["retired"])<=3
        if key in prev:assert a["before"]==prev[key]
        prev[key]=a["after"]
        for q in a["observed_evidence"].values():
            assert q["sign"]==(1 if q["feedback_rmse"]<=.20 else -1 if q["feedback_rmse"]>=.32 else 0)
        e=a["event"]
        if e["action"]!="none":
            transitions+=1
            ev=a["observed_evidence"][e["admitted"]]
            assert ev["accepted"] and ev["sign"]==1 and ev["feedback_rmse"]+.02<a["observed_evidence"][e["retired"]]["feedback_rmse"]
        if e["action"]=="restore":assert e["new_version"]==e["old_version"]+1
        shared=(r["split"],r["seed"],r["step"])
        if shared in matches:assert matches[shared]==a["feedback_sha256"]
        else:matches[shared]=a["feedback_sha256"]
    out={}
    for split in ("calibration","evaluation"):
        out[split]={}
        for p in sorted({r["policy"] for r in rs}):
            out[split][p]={}
            for cond in ("pooled","coarse","noisy"):
                a=[r for r in rs if r["split"]==split and r["policy"]==p and (cond=="pooled" or r["condition"]==cond)]
                rec=[r for r in a if yes(r["recurrence"]) and not yes(r["stress"])]
                d=dict(**selective(a),recurrent_rmse=mean(float(r["test_rmse"]) for r in rec),recurrent_exact=sum(int(r["exact"]) for r in rec),
                       contamination=mean(int(r["tainted_post"])>0 for r in a),final_tainted=sum(int(r["tainted_post"])>0 for r in a if r["step"]=="47"),
                       restorations=sum(yes(r["rollback"]) for r in rec))
                q=s["metrics"][split][p][cond]
                assert close(d["recurrent_rmse"],q["recurrent_rmse"]) and d["wrong_accepted"]==q["incorrect_accepted"] and d["accepted"]==q["accepted_n"]
                assert close(d["coverage"],q["supported_coverage"]) and close(d["contamination"],q["poison_occupancy"]) and d["final_tainted"]==q["final_tainted_streams"]
                out[split][p][cond]=d
    comparator=min(("random_evict","score_only"),key=lambda p:(out["calibration"][p]["pooled"]["recurrent_rmse"],p))
    assert comparator==s["comparator"]
    return dict(rows=len(rs),audit_records=len(rs),transitions=transitions,checks="raw hashes, state continuity, evidence sign/admission/restoration, same feedback across conditions, counts and scores",comparator=comparator,stats=out)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=ROOT/"experiments/rra_consolidation/audit_027_029.json");args=p.parse_args()
    output={"status":"independent raw-ledger calculations on same project; not independent replication","rra027":audit27(),"rra028":audit28(),"rra029":audit29()}
    args.output.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print({k:{x:v[x] for x in v if x in ("rows","source_rows","audit_records","checks","transitions")} for k,v in output.items() if isinstance(v,dict)})
if __name__=="__main__":main()
