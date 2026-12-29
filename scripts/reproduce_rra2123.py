"""Verify deterministic byte replay, including frozen archive and sources."""
import argparse,lzma
from pathlib import Path
def raw(path,base):
    p=path/f"{base}.csv.xz"
    if p.exists():return lzma.decompress(p.read_bytes())
    parts=sorted(path.glob(f"{base}.part*.csv.xz"))
    assert parts,base+" missing"
    return b"".join(lzma.decompress(q.read_bytes()) for q in parts)
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();ref=Path(__file__).resolve().parents[1]/"experiments/rra"
    for v in ("021","022","023"):
        ar=ref/f"rra{v}";run=a.output/f"rra{v}"
        assert (run/"worlds.csv").read_bytes()==raw(ar,"worlds"),v+" rows differ"
        assert (run/"summary.json").read_bytes()==(ar/"summary.json").read_bytes(),v+" summary differs"
        if v=="023":
            assert (run/"source_worlds.csv").read_bytes()==raw(ar,"source_worlds")
            assert (run/"archive.json").read_bytes()==(ar/"archive.json").read_bytes()
        print(v,"exact")
if __name__=="__main__":main()
