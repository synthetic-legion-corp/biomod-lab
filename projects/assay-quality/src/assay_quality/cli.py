"""CLI: python -m assay_quality.cli --seed 42 [--quality good|poor]"""
import argparse, json
from .sim import run_qc
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--quality", choices=["good", "poor"], default="good")
    a = ap.parse_args(argv); print(json.dumps(run_qc(a.seed, a.quality), indent=2, sort_keys=True))
if __name__ == "__main__": main()
