"""Evidence review gate; never infer factual accuracy from a URL."""
from agents.researcher import allowed

def review_candidate(candidate):
    result = dict(candidate)
    sources = result.get("sources", [])
    result["verification"] = "pending" if sources and all(allowed(s) for s in sources) else "rejected"
    result["review_required"] = True
    return result
