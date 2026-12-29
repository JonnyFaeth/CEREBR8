"""Independent descriptive scoring/accounting from 024–026 archived result rows.

No new fitting. Run after all results are available. The revision audit ledger is
validated separately by its decompressed hash and version continuity.
"""
import argparse, csv, gzip, hashlib, io, json, lzma, math
from pathlib import Path
from collections import defaultdict
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/"experiments/rra"

def read_bytes(folder, basename):
    folder=Path(folder)
    for ext,read in ((".xz",lzma.decompress),(".gz",gzip.decompress),("",lambda x:x)):
        path=folder/(basename+ext)
        if path.exists():return read(path.read_bytes())
        packed=sorted(folder.glob(basename+".part*"+ext)) if ext else []
        if packed:return read(b"".join(x.read_bytes() for x in packed))
        paths=sorted(folder.glob(basename.split(".")[0]+".part*"+("." + basename.split(".")[-1])+ext))
        if paths:return b"".join(read(x.read_bytes()) for x in paths)
    # Byte-split archives, if present (single compression stream).
    for ext,read in ((".xz",lzma.decompress),(".gz",gzip.decompress)):
        paths=sorted(folder.glob(basename+ext+".part*"))
        if paths:return read(b"".join(p.read_bytes() for p in paths))
    raise FileNotFoundError(basename)

def records(folder,basename="worlds.csv"):
    raw=read_bytes(folder,basename)
    rows=list(csv.DictReader(io.StringIO(raw.decode())))
    assert rows and all(None not in r and all(v is not None for v in r.values()) for r in rows)
    return rows

def yes(v):return str(v).lower() in ("true","1")
def close(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
def selective(rows, supported=lambda r:not yes(r["stress"]), wrong=lambda r:not yes(r["correct"])):
    acc=[r for r in rows if yes(r["accepted"])]
    supp=[r for r in rows if supported(r)]
    stress=[r for r in rows if not supported(r)]
    return dict(accepted=len(acc),wrong_accepted=sum(wrong(r) for r in acc),risk=sum(wrong(r) for r in acc)/len(acc) if acc else None,
                supported=len(supp),inlibrary_accepted=sum(yes(r["accepted"]) for r in supp),coverage=mean(yes(r["accepted"]) for r in supp),
                stress=len(stress),stress_rejected=sum(not yes(r["accepted"]) for r in stress) if stress else None)

def audit24():
    f=BASE/"rra024"; rows=records(f,"runs.csv"); summary=json.loads((f/"summary.json").read_text())
    assert len(rows)==356 and len({(r["stage"],r["task"],r["seed"],r["method"]) for r in rows})==356
    p=ROOT/"docs/rra/PROTOCOL_024.md"; script=ROOT/"scripts/run_rra_024.py"
    assert hashlib.sha256(p.read_bytes()).hexdigest()==summary["protocol_sha256"]
    assert hashlib.sha256(script.read_bytes()).hexdigest()==summary["runner_sha256"]
    split=json.loads((f/"splits.json").read_text())
    assert len(split)==44
    for s in split:
        train,sel,cal,test = (set(s[k]) for k in ("train","selection","calibration","test"))
        assert not (train&sel or train&cal or sel&cal)
        if s["stage"]!="measured": assert not test&(train|sel|cal)
    stats={}
    for stage in ("development","heldout","measured"):
        stats[stage]={}
        for m in sorted({r["method"] for r in rows if r["stage"]==stage}):
            a=[r for r in rows if r["stage"]==stage and r["method"]==m]
            fam={k:mean(float(r["test_nrmse"]) for r in a if r["family"]==k) for k in sorted({r["family"] for r in a})}
            acc=[r for r in a if yes(r["accepted"])]; bad=sum(yes(r["bad"]) for r in acc)
            d=dict(n=len(a),mean_nrmse=mean(fam.values()),family_mean_nrmse=fam,accepted=len(acc),bad_accepted=bad,
                   coverage=len(acc)/len(a),risk=bad/len(acc) if acc else None,catastrophic=sum(yes(r["catastrophic"]) for r in a))
            original=summary["stages"][stage][m]
            assert all(close(d[k],original[k]) for k in ("mean_nrmse","coverage","n","accepted","bad_accepted","catastrophic"))
            assert d["risk"]==original["accepted_risk"]
            stats[stage][m]=d
    comparator=min((m for m in stats["development"] if m!="rra_robust"),key=lambda m:(stats["development"][m]["mean_nrmse"],m))
    assert comparator==summary["development_selected_comparator"]
    return dict(rows=len(rows),unique_splits=len(split),development_comparator=comparator,checks="scores, gate counts, protocol and runner hashes, split disjointness",stats=stats)

def audit25():
    f=BASE/"rra025"; rows=records(f); src=records(f,"source_worlds.csv"); summary=json.loads((f/"summary.json").read_text())
    assert len(rows)==2304 and len(src)==192 and len({(r["split"],r["seed"],r["episode"],r["policy"]) for r in rows})==2304
    assert set((float(r["total_labels"]),float(r["total_fits"])) for r in rows)=={(126.,64.)}
    groups=defaultdict(list)
    for r in rows:groups[r["split"],r["seed"],r["policy"]].append(r)
    for k,a in groups.items():
        assert len(a)==32 and sum(float(r["total_labels"]) for r in a)==4032 and sum(float(r["total_fits"]) for r in a)==2048
    assert all(int(r["paid_labels"])==84 and int(r["fits"])==64 for r in src)
    stats={}
    for split in ("development","evaluation"):
        stats[split]={}
        for pol in sorted({r["policy"] for r in rows}):
            a=[r for r in rows if r["split"]==split and r["policy"]==pol]
            related=[r for r in a if r["family"].startswith("related")]
            d=dict(**selective(a),related_nrmse=mean(float(r["nrmse"]) for r in related),
                   related_exact=sum(int(r["structural"]) for r in related),related_n=len(related),
                   unrelated_nrmse=mean(float(r["nrmse"]) for r in a if r["family"]=="unrelated"))
            s=summary["splits"][split][pol]
            assert close(d["related_nrmse"],s["related_nrmse"]) and d["related_exact"]==s["related_exact"]
            assert d["accepted"]==s["accepted"] and d["wrong_accepted"]==s["wrong"] and close(d["coverage"],s["inlib"])
            stats[split][pol]=d
    comparator=min((p for p in stats["development"] if not p.startswith("memory")),key=lambda p:(stats["development"][p]["related_nrmse"],p))
    assert comparator==summary["chosen_baseline_from_development"]
    return dict(rows=len(rows),source_rows=len(src),development_comparator=comparator,total_labels=126,total_fits=64,checks="source counts, all block budgets, related error/structure, selective counts",stats=stats)

def audit26():
    f=BASE/"rra026"; raw=read_bytes(f,"worlds.csv"); rows=list(csv.DictReader(io.StringIO(raw.decode())))
    s=json.loads((f/"summary.json").read_text())
    assert len(rows)==10368 and len({(r["split"],r["seed"],r["step"],r["policy"]) for r in rows})==10368
    assert set((r["labels"],r["fits"],r["active_n"]) for r in rows)=={("84","6","3")}
    assert max(int(r["retired_n"]) for r in rows)<=3
    assert hashlib.sha256(raw).hexdigest()==s["worlds_sha256"]
    lograw=read_bytes(f,"audit.jsonl")
    assert hashlib.sha256(lograw).hexdigest()==s["audit_sha256"]
    stats={}
    prev={}
    for r,line in zip(rows,io.BytesIO(lograw),strict=True):
        log=json.loads(line)
        key=r["split"],int(r["seed"]),r["policy"]
        assert (log["split"],log["seed"],log["policy"],log["step"])==(*key,int(r["step"]))
        assert log["chosen"]==r["chosen"] and log["prediction_locked"] and len(log["observed_evidence"])==6
        assert len(log["before"]["active"])==len(log["after"]["active"])==3
        assert len(log["after"]["retired"])<=3
        if key in prev:assert log["before"]==prev[key]
        prev[key]=log["after"]
        event=log["event"]
        if event["action"]!="none":
            ev=log["observed_evidence"][event["admitted"]]
            assert ev["accepted"] and ev["sign"]==1
            assert ev["feedback_rmse"]+.02<log["observed_evidence"][event["retired"]]["feedback_rmse"]
        if event["rollback"]:
            assert event["new_version"]==event["old_version"]+1
    for split in ("calibration","evaluation"):
        stats[split]={}
        for pol in sorted({r["policy"] for r in rows}):
            a=[r for r in rows if r["split"]==split and r["policy"]==pol]
            rec=[r for r in a if yes(r["recurrence"]) and not yes(r["stress"])]
            d=dict(**selective(a),recurrent_rmse=mean(float(r["test_rmse"]) for r in rec),
                   recurrent_exact=sum(int(r["exact"]) for r in rec),
                   recurrent_n=len(rec),poison_final=sum(yes(r["poison_post"]) for r in a if r["step"]=="71"),
                   poison_active_fraction=mean(yes(r["poison_post"]) for r in a),rollbacks=sum(yes(r["rollback"]) for r in a))
            q=s["splits"][split][pol]
            assert close(d["recurrent_rmse"],q["recurrent_rmse"]) and d["wrong_accepted"]==q["wrong_accepted"] and d["poison_final"]==q["poison_final"]
            stats[split][pol]=d
    return dict(rows=len(rows),audit_records=len(rows),checks="hashes, continuity, admission/rollback evidence provenance, resource counts, raw outcome aggregation",stats=stats)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=ROOT/"experiments/rra_consolidation/audit_024_026.json")
    a=p.parse_args()
    result={"status":"independent raw-ledger calculations on same project; not external replication","rra024":audit24(),"rra025":audit25(),"rra026":audit26()}
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print({k:{x:v[x] for x in v if x in ("rows","source_rows","audit_records","checks")} for k,v in result.items() if isinstance(v,dict)})
if __name__=="__main__":main()
