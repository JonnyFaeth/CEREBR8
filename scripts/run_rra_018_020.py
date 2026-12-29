"""Execute prospective RRA-018–020 protocols."""
import argparse
from pathlib import Path
from cerebr8.rra_aware_verification import experiment18
from cerebr8.rra_stable_sparse import experiment19
from cerebr8.rra_grammar import experiment20

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("experiments/rra"));p.add_argument("--version",choices=("18","19","20","all"),default="all");a=p.parse_args()
    for v,f in (("18",experiment18),("19",experiment19),("20",experiment20)):
        if a.version in (v,"all"):
            r=f(a.output/f"rra0{v}");print(v,{k:z for k,z in r["summary"].items() if k.startswith("h")},flush=True)
if __name__=="__main__":main()
