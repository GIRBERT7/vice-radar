"""Collect candidates and prepare briefs only from explicitly reviewed evidence."""
import argparse
import json
from pathlib import Path
from agents.researcher import collect
from agents.verifier import review_candidate
from agents.scriptwriter import build_brief

def run(feed_urls, reviewed):
    candidates=[review_candidate(c) for c in collect(feed_urls)]
    briefs=[]
    for item in reviewed:
        if item.get("verification")=="verified" and review_candidate(item)["verification"]=="pending":
            briefs.append(build_brief(item))
    return {"candidates":candidates,"briefs":briefs,"publication_allowed":False,
            "status":"awaiting_script" if briefs else "awaiting_evidence_review"}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--feed",action="append",default=[])
    p.add_argument("--reviewed",type=Path)
    a=p.parse_args()
    reviewed=json.loads(a.reviewed.read_text(encoding="utf-8")) if a.reviewed else []
    result=run(a.feed,reviewed)
    out=Path("output"); out.mkdir(exist_ok=True)
    (out/"editorial-queue.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
