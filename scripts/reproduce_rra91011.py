"""Replay RRA-009–011; compare deterministic data, excluding instrumentation."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import csv,gzip,json,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from cerebr8.rra_flexibility import experiment9
from cerebr8.rra_verification import experiment10
from cerebr8.rra_audit import experiment11

def records(path):
    p=path/"worlds.csv"
    f=p.open(newline="") if p.exists() else gzip.open(path/"worlds.csv.gz","rt",newline="")
    with f:
        return [{k:v for k,v in r.items() if k not in ("elapsed_s","peak_bytes")} for r in csv.DictReader(f)]
def main():
    with tempfile.TemporaryDirectory() as tmp:
        for n,run in ((9,lambda p:experiment9(p,instrument=False)),(10,experiment10),(11,experiment11)):
            src=ROOT/"experiments"/"rra"/f"rra{n:03d}";dst=Path(tmp)/f"rra{n:03d}"
            run(dst)
            a,b=records(src),records(dst)
            assert a==b,f"RRA-{n:03d}: records differ"
            s,t=[json.loads((p/"summary.json").read_text()) for p in (src,dst)]
            s.pop("python",None);t.pop("python",None)
            assert s==t,f"RRA-{n:03d}: summary differs"
            if n==9:assert all(int(r["work"])<=int(r["budget"]) for r in a)
            elif n==10:assert all(int(r["training"])==18 and int(r["validation"])==24 for r in a)
            else:assert all(int(r["observations"])==54 for r in a)
            print(f"RRA-{n:03d}: {len(a)} non-instrumentation records reproduced")
if __name__=="__main__":main()
