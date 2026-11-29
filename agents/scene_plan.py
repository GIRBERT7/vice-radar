"""Validate scene plans independently of the AI provider."""
import math

def validate(plan):
    scenes=plan.get("scenes")
    if not isinstance(scenes,list) or not 2<=len(scenes)<=20:
        raise ValueError("Expected 2 to 20 scenes")
    total=0
    for scene in scenes:
        for field in ("narration","caption"):
            if not isinstance(scene.get(field),str) or not scene[field].strip() or len(scene[field])>500:
                raise ValueError("Invalid "+field)
        seconds=scene.get("seconds")
        if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 1<=seconds<=15:
            raise ValueError("Invalid scene duration")
        total+=seconds
        if scene.get("visual") not in ("original_radar","original_typography","original_abstract_map"):
            raise ValueError("Visual requires separate rights review")
        if scene.get("motion") not in ("zoom","pan","pulse","slide"):
            raise ValueError("Unsupported motion")
    if not 15<=total<=60:
        raise ValueError("Expected 15 to 60 seconds")
    return {"scenes":scenes,"planned_duration":total,"status":"pending_render","publication_allowed":False}
