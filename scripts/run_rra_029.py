"""RRA-029 protocol runner: pre-freeze --smoke only."""
import argparse,csv,hashlib,io,json,lzma,platform,sys
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from cerebr8.rra_revision_ablation import *

def dump(root,name,content):
    x=lzma.compress(content,preset=6)
    chunks=[x[i:i+400000] for i in range(0,len(x),400000)]
    for i,ch in enumerate(chunks,1):(root/f"{name}.part{i:02d}.xz").write_bytes(ch)
    return dict(parts=len(chunks),compressed_bytes=len(x),compressed_sha256=hashlib.sha256(x).hexdigest(),raw_sha256=hashlib.sha256(content).hexdigest())

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--smoke",action="store_true");ap.add_argument("--output",type=Path,default=Path("experiments/rra/rra029"));a=ap.parse_args()
    if a.smoke:
        q=np.array([[-.6,.3],[.2,.9],[-.9,-.2],[.7,-.9],[.4,.4],[.1,-.2]])
        y=basis("product_waves",*q.T)
        for p in POLICIES:
            bank=Archive(p);ch,models=choose(bank,"A",2,0,(q,y),(q,y),(q,y),(q,y));assert len(models)==FITS
            bank.update("A",2,0,score_feedback(models,(q,y)));assert len(bank.active)==3
        print("Handmade-array smoke passed")
        return
    start=perf_counter();rows=[];audit=[]
    for split,seeds in (("calibration",CAL_SEEDS),("evaluation",EVAL_SEEDS)):
        for seed in seeds:
            for row,record in rows_for_seed(seed,split):rows.append(row);audit.append(record)
    s=io.StringIO(newline="");w=csv.DictWriter(s,fieldnames=rows[0].keys(),lineterminator="\n");w.writeheader();w.writerows(rows)
    raw=s.getvalue().encode()
    logs=("\n".join(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False) for x in audit)+"\n").encode()
    a.output.mkdir(parents=True,exist_ok=True)
    z=summarize(rows);z.update(files={"worlds":dump(a.output,"worlds.csv",raw),"audit":dump(a.output,"audit.jsonl",logs)},rows=len(rows),python=platform.python_version(),numpy=np.__version__)
    (a.output/"summary.json").write_text(json.dumps(z,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps(dict(h29=z["h29"],gates=z["gates"],comparator=z["comparator"],relative_improvement=z["relative_improvement"],rows=len(rows),seconds=perf_counter()-start)))
if __name__=="__main__":main()
