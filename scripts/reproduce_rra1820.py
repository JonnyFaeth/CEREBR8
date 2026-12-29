"""Verify a replay against exact committed raw CSV and JSON summaries."""
import argparse,lzma
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    ref=Path(__file__).resolve().parents[1]/"experiments/rra"
    for v in ("018","019","020"):
        archive=ref/f"rra{v}";run=a.output/f"rra{v}"
        assert (run/"worlds.csv").read_bytes()==lzma.decompress((archive/"worlds.csv.xz").read_bytes()),v+" rows differ"
        assert (run/"summary.json").read_bytes()==(archive/"summary.json").read_bytes(),v+" summary differs"
        print(v,"exact")
if __name__=="__main__":main()
