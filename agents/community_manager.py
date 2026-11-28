"""Deterministic editorial selection; no external AI or paid services."""
def select_topics(candidates, limit=2):
    eligible = []
    seen = set()
    for item in candidates:
        key = item["topic"].strip().casefold()
        if key in seen or item.get("verification") != "verified" or not item.get("sources"):
            continue
        seen.add(key)
        score = sum(max(0, min(10, item.get(k, 0))) * w for k,w in
                    [("interest", .4), ("originality", .35), ("timeliness", .25)])
        eligible.append(dict(item, editorial_score=round(score, 2), approval_required=True))
    return sorted(eligible, key=lambda x: -x["editorial_score"])[:limit]
