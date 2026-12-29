ASSETS = {"CNC-001": 5, "Assembly-002": 8, "Packaging-003": 12}


def validate(asset, data, now, last):
    if asset not in ASSETS:
        return "unknown machine"
    if not isinstance(data, dict):
        return "invalid payload"
    for key, limit in dict(ts=now+10, temperature=110, vibration=20,
                           power=50, running=1, units=ASSETS[asset],
                           rejects=ASSETS[asset]).items():
        value = data.get(key)
        types = (int, float) if key in ("temperature", "vibration", "power") else (int,)
        if type(value) not in types or not 0 <= value <= limit:
            return f"invalid {key}"
    if data["ts"] < now-15 or data["ts"] <= last:
        return "stale or duplicate"
    if data["rejects"] > data["units"] or (not data["running"] and data["units"]):
        return "inconsistent counts"


def metrics(rows, capacity):
    # Each row represents five scheduled seconds.
    total = sum(r["units"] for r in rows)
    bad = sum(r["rejects"] for r in rows)
    active = sum(r["running"] for r in rows)
    return dict(oee=100*(total-bad)/(capacity*len(rows)),
                availability=100*active/len(rows),
                downtime=5*(len(rows)-active), output=total,
                defect=100*bad/total if total else 0)
