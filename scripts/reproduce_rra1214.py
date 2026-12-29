"""Replay 012–014; optionally compare 012/013 in another Python runtime."""
import argparse,csv,gzip,json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def records(path):
    p=path/"worlds.csv"
    f=p.open(newline="") if p.exists() else gzip.open(path/"worlds.csv.gz","rt",newline="")
    with f:
        return [{k:v for k,v in r.items() if k not in ("elapsed_s","peak_bytes")} for r in csv.DictReader(f)]
def run(python,base,versions):
    env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    for n in versions:
        src=ROOT/"experiments"/"rra"/f"rra{n:03d}";dst=base/f"rra{n:03d}"
        args=[python,"-m","cerebr8.cli",f"rra{n}","--output",str(dst)]
        if n==13:args+=["--prior-summary",str(base/"rra012"/"summary.json"),"--no-trace"]
        subprocess.run(args,cwd=ROOT,env=env,stdout=subprocess.DEVNULL,check=True)
        a,b=records(src),records(dst);assert a==b,f"RRA-{n:03d}: deterministic rows differ"
        s,t=[json.loads((p/"summary.json").read_text()) for p in (src,dst)]
        s.pop("python",None);t.pop("python",None)
        assert s==t,f"RRA-{n:03d}: summary differs"
        print(f"{python} RRA-{n:03d}: {len(a)} rows and summary match",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--alternate-python");args=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        run(sys.executable,base/"primary",(12,13,14))
        if args.alternate_python:run(args.alternate_python,base/"alternate",(12,13))
if __name__=="__main__":main()
