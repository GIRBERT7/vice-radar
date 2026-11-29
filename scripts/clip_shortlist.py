"""Produce an editorial shortlist from discovered YouTube metadata.

Metadata cannot prove that footage is authentic or licensed.
"""
import json
from pathlib import Path

KEYWORDS = {
    "bugs": ("bug", "glitch", "broken", "fail"),
    "npc": ("npc", "random", "encounter"),
    "vehicles": ("car", "vehicle", "physics"),
    "secrets": ("easter egg", "secret", "hidden"),
    "map": ("map", "explor"),
    "realism": ("realistic", "realism", "detail"),
    "weather": ("weather", "rain", "storm"),
    "moments": ("funny", "wtf", "crazy"),
}
LOW_PRIORITY = ("top 500", "top 250", "top 100", "reaction", "compilation", "ultimate comparison")

def rank(item):
    title=str(item.get("title") or "").casefold()
    duration=item.get("duration_seconds")
    score=sum(12 for terms in KEYWORDS.values() if any(term in title for term in terms))
    if isinstance(duration,(int,float)):
        if duration <= 180: score += 16
        elif duration <= 900: score += 9
        elif duration > 1500: score -= 12
    if any(term in title for term in LOW_PRIORITY): score -= 18
    return score

def shortlist(candidates,limit=12):
    ranked=sorted(candidates,key=lambda i:(-rank(i),str(i.get("title",""))))
    result=[]
    for item in ranked[:limit]:
        result.append({
            "title":item.get("title"),"uploader":item.get("uploader"),
            "url":item.get("url"),"duration_seconds":item.get("duration_seconds"),
            "interest_score":rank(item),
            "authenticity":"pending_video_review",
            "reuse_permission":"pending_creator_permission_or_license",
            "specific_moment":"not_identified",
            "video_analysis_completed":False,
            "publication_allowed":False,
        })
    return {"shortlist":result,"status":"metadata_only_pending_visual_and_rights_review","publication_allowed":False}

if __name__=="__main__":
    path=Path("output/clip-candidates.json")
    data=json.loads(path.read_text(encoding="utf-8"))
    output=shortlist(data["candidates"])
    Path("output/clip-shortlist.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Shortlisted:",len(output["shortlist"]),"of",len(data["candidates"]))
