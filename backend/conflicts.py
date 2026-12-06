import json, time
from pathlib import Path
from verify_calc import scope2_location

def conflicts_path(run_id, base="data/runs"):
    return Path(base) / run_id / "conflicts.json"

def load(run_id, base="data/runs"):
    p = conflicts_path(run_id, base)
    return json.loads(p.read_text()) if p.exists() else []

def resolve(run_id, conflict_id, decision, chosen_mwh, user, reason, base="data/runs"):
    items = load(run_id, base)
    for c in items:
        if c["conflict_id"] == conflict_id:
            if decision == "choose" and chosen_mwh not in c["values_mwh"]:
                raise ValueError("chosen value must be one of the conflicting values")
            c.update(status="resolved" if decision == "choose" else "evidence_requested",
                     resolution=decision, chosen_mwh=chosen_mwh if decision == "choose" else None,
                     resolved_by=user, reason=reason, resolved_at=time.strftime("%Y-%m-%d %H:%M"))
    conflicts_path(run_id, base).write_text(json.dumps(items, indent=1))
    return items

def calculate_after_decisions(checks, run_id, base="data/runs"):
    decided = {c["conflict_id"]: c for c in load(run_id, base)}
    out = []
    for chk in checks:
        cid = f"{run_id}-{chk['facility']}-{chk['year']}".replace(" ", "_")
        c = decided.get(cid)
        if chk["status"] == "conflict" and c and c["status"] == "resolved":
            fixed = dict(chk, status="consistent", values_mwh=[c["chosen_mwh"]])
            r = scope2_location(fixed)
            r.update(facility=chk["facility"], note=f"value chosen by {c['resolved_by']}: {c['reason']}")
        else:
            r = dict(facility=chk["facility"], **scope2_location(chk))
        out.append(r)
    return out
