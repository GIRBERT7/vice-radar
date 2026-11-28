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
