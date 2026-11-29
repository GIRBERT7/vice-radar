"""Prepare original motion-comic art briefs; never call paid providers."""
from agents.scene_plan import validate

STYLE = ("Original cinematic graphic novel, detailed ink outlines, "
         "tropical urban atmosphere, coral and violet lighting, "
         "layered composition, vertical 9:16, no logos or embedded text.")

def storyboard(plan):
    validate(plan)
    shots=[]
    for i, scene in enumerate(plan["scenes"]):
        shots.append({
            "id": f"shot-{i+1:03d}",
            "narration": scene["narration"],
            "caption": scene["caption"],
            "seconds": scene["seconds"],
            "art_brief": STYLE + " Editorial context: " + scene["narration"],
            "layers": ["background", "foreground"],
            "camera": ["push_in", "pan", "pull_out"][i%3],
            "character_references": [],
            "asset_status": "pending_original_art",
            "rights_status": "pending",
            "illustration_label": "Recreación ilustrada"
        })
    return {"style":"motion_comic","shots":shots,
            "provider_enabled":False,"publication_allowed":False}

if __name__ == "__main__":
    import argparse, json
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("plan",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    result=storyboard(json.loads(a.plan.read_text(encoding="utf-8")))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
