"""CLI: python -m lab_automation_adapters.cli --seed 42 [--fault door|estop]"""
import argparse, json
from .sim import run_workcell
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fault", choices=["door", "estop"], default=None)
    a = ap.parse_args(argv); print(json.dumps(run_workcell(a.seed, a.fault), indent=2, sort_keys=True))
if __name__ == "__main__": main()
