import argparse
from pathlib import Path
from cerebr8.rra_active_verify import experiment21
from cerebr8.rra_solver_selection import experiment22
from cerebr8.rra_rep_memory import experiment23
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("experiments/rra"));p.add_argument("--version",choices=("21","22","23","all"),default="all");a=p.parse_args()
    for v,f in (("21",experiment21),("22",experiment22),("23",experiment23)):
        if a.version in (v,"all"):
            r=f(a.output/f"rra0{v}");print(v,{k:z for k,z in r["summary"].items() if k.startswith("h")},flush=True)
if __name__=="__main__":main()
