"""Compare original and separately rerun RRA-025, excluding process timing."""
import argparse
import csv
import hashlib
import json
import lzma
from pathlib import Path

def without_timing(x):
    if isinstance(x,dict):
        return {k:without_timing(v) for k,v in x.items() if "process_seconds" not in k}
    if isinstance(x,list):
        return [without_timing(v) for v in x]
    return x

def read(path):
    if path.name.endswith(".csv.xz"):
        with lzma.open(path,"rt",newline="") as f:return without_timing(list(csv.DictReader(f)))
    if path.name.endswith(".json.xz"):
        with lzma.open(path,"rt") as f:return without_timing(json.load(f))
    return without_timing(json.loads(path.read_text()))

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("original",type=Path)
    p.add_argument("replay",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out={"status":"same-host deterministic non-timing comparison; not independent replication","files":{}}
    for name in ("worlds.csv.xz","source_worlds.csv.xz","archives.json.xz","summary.json"):
        original,replay=read(a.original/name),read(a.replay/name)
        out["files"][name]={"exact_non_timing_match":original==replay,
            "original_non_timing_sha256":digest(original),"replay_non_timing_sha256":digest(replay),
            "rows_or_blocks":len(original) if isinstance(original,list) else None}
    out["all_match"]=all(r["exact_non_timing_match"] for r in out["files"].values())
    s=json.dumps(out,indent=2)+"\n"
    if a.output:a.output.write_text(s)
    print(s,end="")
    if not out["all_match"]:raise SystemExit(1)

if __name__=="__main__":main()
