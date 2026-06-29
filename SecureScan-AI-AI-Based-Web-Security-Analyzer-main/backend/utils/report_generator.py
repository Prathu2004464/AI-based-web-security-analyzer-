def generate_summary(vulns: list) -> dict:
    counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Info": 0}
    for v in vulns:
        sev = v.get("severity", "Info")
        if sev in counts:
            counts[sev] += 1
        else:
            counts["Info"] += 1
    return counts
