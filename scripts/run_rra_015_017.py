"""Run all frozen protocols; output directory is explicit."""
import argparse
from pathlib import Path
from cerebr8.rra_transfer_verifier import experiment15
from cerebr8.rra_temporal import experiment16
from cerebr8.rra_sysid import experiment17
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("experiments/rra"));p.add_argument("--version",choices=("15","16","17","all"),default="all");a=p.parse_args()
    for version,fn in (("15",experiment15),("16",experiment16),("17",experiment17)):
        if a.version in (version,"all"):
            r=fn(a.output/f"rra0{version}");print(version,{k:v for k,v in r["summary"].items() if k.startswith("h")},flush=True)
if __name__=="__main__":main()
