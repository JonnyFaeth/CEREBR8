"""Execute frozen RRA-027 protocol."""
import argparse
from pathlib import Path
from cerebr8.rra_applicability import experiment27

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("experiments/rra/rra027"))
    args=p.parse_args()
    result=experiment27(args.output)
    print({k:v for k,v in result.items() if k.endswith("_pass") or k=="h27"},flush=True)

if __name__=="__main__":main()
