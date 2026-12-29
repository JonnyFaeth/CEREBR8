"""Execute frozen RRA-025 protocol."""
import argparse
from pathlib import Path
from cerebr8.rra_cost_memory import experiment25

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("experiments/rra/rra025"))
    args=p.parse_args()
    r=experiment25(args.output)
    print({k:v for k,v in r.items() if k.endswith("_pass") or k=="h25"},flush=True)

if __name__=="__main__":main()
