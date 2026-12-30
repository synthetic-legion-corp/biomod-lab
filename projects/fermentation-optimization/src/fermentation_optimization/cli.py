"""CLI: python -m fermentation_optimization.cli --seed 42"""
import argparse, json
from .sim import run_fermentation
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args(argv); print(json.dumps(run_fermentation(a.seed), indent=2, sort_keys=True))
if __name__ == "__main__": main()
