"""Re-run frozen RRA-006–008 and verify non-timing records/summary equality."""
import csv,gzip,json,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from cerebr8.rra_transfer import experiment6
from cerebr8.rra_continuous import experiment7
from cerebr8.rra_delayed import experiment8

def records(path):
    csvpath=path/"worlds.csv"
    handle=csvpath.open(newline="") if csvpath.exists() else gzip.open(path/"worlds.csv.gz","rt",newline="")
    with handle as f:
        return [{k:v for k,v in r.items() if k!="elapsed_s"} for r in csv.DictReader(f)]
def main():
    with tempfile.TemporaryDirectory() as tmp:
        for n,run in [(6,experiment6),(7,experiment7),(8,experiment8)]:
            src=ROOT/"experiments"/"rra"/f"rra00{n}"
            dst=Path(tmp)/f"rra00{n}"
            run(dst);a,b=records(src),records(dst)
            assert a==b,f"RRA-00{n}: mismatched records"
            s,t=[json.loads((p/"summary.json").read_text()) for p in (src,dst)]
            # Python version metadata may differ in an external replication.
            s.pop("python",None);t.pop("python",None)
            assert s==t,f"RRA-00{n}: mismatched summaries"
            if n==6:assert all(int(r["work"])<=int(r["budget"]) for r in a)
            else:assert all(int(r["observations"])==int(r["acquired"])+int(r["validation"]) for r in a)
            print(f"RRA-00{n}: {len(a)} non-timing records reproduced")
if __name__=="__main__":main()
