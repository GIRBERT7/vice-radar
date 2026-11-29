import json
from pathlib import Path
from agents.prepare_production import topic_key

def register(history, plan, review):
    if review.get("technical_status") != "PASS":
        raise ValueError("Successful technical review required")
    topic=plan["topic"]
    if not isinstance(topic,str) or not topic_key(topic):
        raise ValueError("Invalid topic")
    if topic_key(topic) not in {topic_key(x) for x in history}:
        return history+[topic]
    return history

if __name__=="__main__":
    p=Path("config/produced_topics.json")
    out=Path("output")
    history=json.loads(p.read_text(encoding="utf-8"))
    updated=register(history,json.loads((out/"editorial-plan.json").read_text()),json.loads((out/"review-record.json").read_text()))
    if updated!=history:
        p.write_text(json.dumps(updated,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
