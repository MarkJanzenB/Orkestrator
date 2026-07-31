"""One-shot ACP timeline extract for Operation WAAAGH. Not part of product."""
from __future__ import annotations

import json
import sys
from pathlib import Path

log = Path(sys.argv[1])
rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
print(f"TOTAL_SHOUTS={len(rows)}")
interesting = {
    "acp.admit",
    "acp.reject",
    "foreman.launch",
    "foreman.result",
    "foreman.destroy",
    "mob.create",
    "mob.destroy",
    "validate.request",
    "validate.result",
    "artifact.commit",
    "job.create",
    "job.persist",
    "job.fail",
}
for r in rows:
    kind = r.get("kind")
    if kind not in interesting:
        continue
    data = r.get("data") or {}
    msg = data.get("message") or {}
    t = msg.get("type") if isinstance(msg, dict) else None
    role = msg.get("from_role") if isinstance(msg, dict) else None
    bits = [r["ts"], f"{kind:18}", f"type={t}", f"role={role}"]
    if kind == "acp.reject":
        bits.append(f"REASON={data.get('reason')}")
    if kind == "artifact.commit":
        bits.append(f"name={data.get('name')} bytes={data.get('bytes')}")
    if kind == "validate.result":
        bits.append(f"ok={data.get('ok')} reasons={data.get('reasons')}")
    if kind == "foreman.result":
        bits.append(f"proposals={data.get('proposal_count')}")
    print(" | ".join(str(b) for b in bits))
