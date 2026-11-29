"""Draft queue; does not publish or grant approval."""
import json
import hashlib
import unicodedata
from pathlib import Path

def enqueue(path, topic, plan):
    from agents.scene_plan import validate
    validate(plan)
    normalized=" ".join(unicodedata.normalize("NFKC",topic).casefold().split())
    if not normalized:
        raise ValueError("Topic required")
    key=hashlib.sha256(normalized.encode()).hexdigest()
    path=Path(path)
    records=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if key in records:
        return {"status":"duplicate","id":key}
    records[key]={"topic":topic,"plan":plan,"status":"draft","publication_allowed":False}
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
    temp.replace(path)
    return {"status":"queued","id":key}
