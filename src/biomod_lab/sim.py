"""Deterministic simulation workcell (open-core).

Simulation only: explicit, seeded, no hardware control, no safety/kernel logic.
Never a substitute for hardware or wet-lab validation.
"""
import random
from .ir import validate_protocol, protocol_digest

def simulate_protocol(protocol, seed=42):
    validate_protocol(protocol)
    rng=random.Random(seed)
    wells={}
    events=[]
    for step in protocol.get("steps",[]):
        op=step["op"]; sid=step["step_id"]
        if op=="liquid_transfer":
            wells[step["dest_well"]]=round(wells.get(step["dest_well"],0)+step["volume_ul"],6)
            events.append({"step_id":sid,"op":op,"well":step["dest_well"],"volume_ul":wells[step["dest_well"]]})
        elif op=="mix":
            events.append({"step_id":sid,"op":op,"well":step["well"],"volume_ul":wells.get(step["well"],0)})
        elif op=="incubate":
            events.append({"step_id":sid,"op":op,"temperature_celsius":step["temperature_celsius"],"duration_s":step["duration_s"]})
        elif op=="assay_read":
            score=round(rng.uniform(0.5,0.95),6)
            events.append({"step_id":sid,"op":op,"well":step["well"],"channel":step["channel"],"stability_score":score})
        elif op=="wash":
            events.append({"step_id":sid,"op":op,"well":step.get("well")})
    return {"protocol_id":protocol["protocol_id"],"protocol_digest":protocol_digest(protocol),
            "seed":seed,"simulation_only":True,"wells":wells,"events":events}
