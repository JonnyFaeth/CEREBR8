"""Frozen RRA-026 runner. Use --smoke only for artificial fixtures pre-freeze."""
import argparse, csv, hashlib, json, lzma, platform, sys
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from cerebr8.rra_revision import CAL_SEEDS,EVAL_SEEDS,rows_for_seed,summarize,Archive,scoring,feedback_evidence,basis,POLICIES

def dump_xz_parts(root, name, content):
    # Split deterministic compressed stream; concatenate parts before xz decoding.
    packed=lzma.compress(content,preset=6)
    chunks=[packed[i:i+400000] for i in range(0,len(packed),400000)]
    for i,chunk in enumerate(chunks,1):
        (root/f"{name}.part{i:02d}.xz").write_bytes(chunk)
    return {"parts":len(chunks),"compressed_bytes":len(packed),
            "compressed_sha256":hashlib.sha256(packed).hexdigest()}

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("experiments/rra/rra026"));p.add_argument("--smoke",action="store_true")
    a=p.parse_args()
    if a.smoke:
        # Artificial exclusively, not the experimental generator or seed stream.
        q=np.array([[-.6,.3],[.2,.9],[-.9,-.2],[.7,-.9],[.4,.4],[.1,-.2]])
        y=basis("cos_nested",*q.T)
        for policy in POLICIES:
            archive=Archive(policy); n,models=scoring(archive,"A",(q,y),(q,y),(q,y),(q,y),0,0)
            ev=feedback_evidence(models,(q,y))
            archive.update("A",0,0,ev); assert len(models)==6 and len(archive.active)==3
        print("Artificial fixture passed");return
    t=perf_counter()
    rows=[];audit=[]
    for split,seeds in (("calibration",CAL_SEEDS),("evaluation",EVAL_SEEDS)):
        for seed in seeds:
            for r,log in rows_for_seed(seed,split):
                rows.append(r);audit.append(log)
    import io
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=rows[0].keys(),lineterminator="\n");w.writeheader();w.writerows(rows)
    raw=s.getvalue().encode()
    logs=("\n".join(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False) for x in audit)+"\n").encode()
    out=a.output;out.mkdir(parents=True,exist_ok=True)
    files={"worlds":dump_xz_parts(out,"worlds.csv",raw),"audit":dump_xz_parts(out,"audit.jsonl",logs)}
    z=summarize(rows)
    z.update(files=files,python=platform.python_version(),numpy=np.__version__,worlds_sha256=hashlib.sha256(raw).hexdigest(),audit_sha256=hashlib.sha256(logs).hexdigest())
    (out/"summary.json").write_text(json.dumps(z,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print(json.dumps({"h26":z["h26"],"gates":z["gates"],"comparator":z["calibration_selected_comparator"],
        "recurrent_relative_reduction":z["recurrent_relative_reduction"],"rows":len(rows),"seconds":perf_counter()-t}))
if __name__=="__main__":main()
