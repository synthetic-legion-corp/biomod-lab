"""CLI: validate / simulate a BioMod IR protocol (simulation only)."""
import argparse, json, sys
from .ir import validate_protocol, protocol_digest
from .sim import simulate_protocol
def main(argv=None):
    p=argparse.ArgumentParser(prog="biomod-lab")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("validate","simulate"):
        s=sub.add_parser(name); s.add_argument("path"); s.add_argument("--seed",type=int,default=42)
    a=p.parse_args(argv)
    proto=json.load(open(a.path))
    if a.cmd=="validate":
        validate_protocol(proto); print(json.dumps({"ok":True,"protocol_digest":protocol_digest(proto)},sort_keys=True))
    else:
        print(json.dumps(simulate_protocol(proto,seed=a.seed),sort_keys=True))
    return 0
if __name__=="__main__": sys.exit(main())
