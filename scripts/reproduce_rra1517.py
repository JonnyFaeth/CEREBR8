"""Compare computed records and summaries to archived exact bytes."""
import argparse
import gzip
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    ref=Path(__file__).resolve().parents[1]/"experiments/rra"
    for v in ("015","016","017"):
        archive=ref/f"rra{v}";run=a.output/f"rra{v}"
        assert (run/"worlds.csv").read_bytes()==gzip.decompress((archive/"worlds.csv.gz").read_bytes()),v+" rows differ"
        assert (run/"summary.json").read_bytes()==(archive/"summary.json").read_bytes(),v+" summary differs"
        print(v,"exact")
if __name__=="__main__":main()
