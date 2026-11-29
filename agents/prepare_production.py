import argparse
import json
from pathlib import Path
from agents.scene_plan import validate
from agents.researcher import allowed

def prepare(brief):
    if brief.get("status")!="awaiting_script" or not brief.get("sources") or not brief.get("evidence"):
        raise ValueError("Reviewed editorial brief required")
    sources=brief["sources"]
    if not isinstance(sources,list) or not all(isinstance(s,str) and allowed(s) for s in sources):
        raise ValueError("Official source URLs required")
    evidence=brief["evidence"]
    if not isinstance(evidence,list) or not all(isinstance(x,str) and x.strip() for x in evidence):
        raise ValueError("Expected reviewed evidence sentences")
    topic=brief["topic"]
    scenes=[{"narration":"Hoy en Vice Radar: "+topic,"caption":topic[:100],"seconds":5,"visual":"original_typography","motion":"zoom"}]
    for sentence in evidence[:4]:
        if len(sentence)>500:
            raise ValueError("Evidence sentence too long")
        places=("Vice City","Leonida Keys","Grassrivers","Port Gellhorn","Ambrosia","Mount Kalaga")
        names=[name for name in places if name.casefold() in sentence.casefold()]
        caption=" / ".join(names) if names else sentence
        scenes.append({"narration":sentence,"caption":caption,"seconds":10,"visual":"original_radar","motion":"pan" if len(scenes)%2 else "pulse"})
    scenes.append({"narration":"¿Qué otro detalle te gustaría explorar?","caption":"VICE RADAR","seconds":5,"visual":"original_typography","motion":"pulse"})
    plan={"scenes":scenes,"sources":brief["sources"],"publication_allowed":False,"editorial_review_required":True,"topic":topic,"evidence":evidence[:4]}
    validate(plan)
    return plan

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("queue",type=Path)
    p.add_argument("destination",type=Path)
    p.add_argument("--topic",default=None)
    a=p.parse_args()
    q=json.loads(a.queue.read_text(encoding="utf-8"))
    if not q.get("briefs"):
        raise SystemExit("No reviewed briefs; production stopped")
    selected=[b for b in q["briefs"] if a.topic is None or b["topic"].casefold()==a.topic.casefold()]
    if not selected:
        raise SystemExit("Requested topic has no reviewed evidence")
    a.destination.parent.mkdir(parents=True,exist_ok=True)
    a.destination.write_text(json.dumps(prepare(selected[0]),ensure_ascii=False,indent=2),encoding="utf-8")
