"""Turn the private run log into the small public file behind the chart: counts per hour, no job names.
Usage: python scripts/build-agent-log.py <folder with events*.jsonl and incidents.json> 2026-12-11 2026-12-29"""
import json, sys, datetime as dt
from pathlib import Path

src, a, b = Path(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3])
days = [(a + dt.timedelta(n)).isoformat() for n in range((b - a).days + 1)]
runs = {d: [0] * 24 for d in days}; failed = {d: [0] * 24 for d in days}; per_job = {}
for name in ("events.old.jsonl", "events.jsonl"):
    for line in (src / name).open(encoding="utf-8"):
        try: e = json.loads(line)
        except ValueError: continue
        d, h = e["at"][:10], int(e["at"][11:13])
        if d not in runs: continue
        if e["kind"] == "start": runs[d][h] += 1
        if e["kind"] == "fail": failed[d][h] += 1; per_job[e["job"]] = per_job.get(e["job"], 0) + 1
raw = json.loads((src / "incidents.json").read_text(encoding="utf-8"))
items = raw.get("incidents", raw) if isinstance(raw, dict) else raw
items = items if isinstance(items, list) else list(items.values())
WHY = {"stale": "a job went quiet", "failed": "a job kept failing", "blocked": "the disk was nearly full"}
flags = []
for x in items:
    if x.get("at", "")[:10] in runs:
        mins = None
        if x.get("status") == "resolved" and x.get("resolved_at"):
            mins = round((dt.datetime.fromisoformat(x["resolved_at"]) - dt.datetime.fromisoformat(x["at"])).total_seconds() / 60)
        flags.append({"d": days.index(x["at"][:10]), "h": int(x["at"][11:13]), "why": WHY[x["kind"]], "mins": mins})
out = {"from": days[0], "to": days[-1], "runs": [runs[d] for d in days], "failed": [failed[d] for d in days], "flags": flags,
       "totals": {"runs": sum(map(sum, runs.values())), "failed": sum(map(sum, failed.values())), "flags": len(flags),
                  "cleared": sum(f["mins"] is not None for f in flags), "worstJobFailed": max(per_job.values())}}
Path(__file__).resolve().parent.parent.joinpath("src/data/agent-log.json").write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
print(out["totals"], "median minutes", sorted(f["mins"] for f in flags if f["mins"] is not None)[out["totals"]["cleared"] // 2])
