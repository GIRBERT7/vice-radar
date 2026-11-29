"""Create conservative metadata drafts from reviewed topics."""
def metadata(topic):
    if topic.get("verification") != "verified" or not topic.get("sources"):
        raise ValueError("Verified topic required")
    title = topic["topic"].strip()
    if not title:
        raise ValueError("Empty topic")
    return {"title":("GTA 6: "+title)[:100],
            "description":title+"\n\nFuentes:\n"+"\n".join(topic["sources"])+"\n\nVice Radar | Canal independiente.",
            "tags":["GTA 6","GTA VI","Vice Radar","Curiosidades GTA"],"approval_required":True}

def from_plan(plan):
    from agents.researcher import allowed
    sources=plan.get("sources",[])
    evidence=plan.get("evidence",[])
    if not plan.get("editorial_review_required") or not sources or not all(allowed(s) for s in sources) or not evidence:
        raise ValueError("Reviewed editorial plan required")
    draft=metadata({"verification":"verified","topic":plan["topic"],"sources":sources})
    draft["description"]=plan["topic"]+"\n\n"+"\n".join(evidence)+"\n\nFuentes oficiales:\n"+"\n".join(sources)+"\n\nVice Radar | Canal independiente.\n#GTA6 #GTAVI #ViceRadar"
    draft["publication_allowed"]=False
    return draft

if __name__=="__main__":
    import json
    from pathlib import Path
    out=Path("output")
    plan=json.loads((out/"editorial-plan.json").read_text(encoding="utf-8"))
    (out/"youtube-metadata.json").write_text(json.dumps(from_plan(plan),ensure_ascii=False,indent=2),encoding="utf-8")
