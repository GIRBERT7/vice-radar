import json
from pathlib import Path
from agents.clip_intake import eligible
from scripts.clip_review_pipeline import prepare
from scripts.visual_ai import describe_frames

def run(root=Path(".")):
    records=json.loads((root/"config/authorized_clips.json").read_text())
    items=eligible(records,root)
    output=root/"output/authorized-analysis"
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    for index,(video,authorization) in enumerate(items[:2]):
        if authorization.get("age_appropriate_review")!="approved":
            results.append({"index":index,"status":"blocked_content_review"})
            continue
        try:
            folder=output/str(index)
            report=prepare(video,authorization,folder)
            observations=describe_frames(folder)
            times={f["file"]:f["seconds"] for f in report["frames"]}
            for observation in observations["observations"]:
                observation["seconds"]=times[observation["frame"]]
            (folder/"ai-observations.json").write_text(json.dumps(observations,indent=2))
            results.append({"index":index,"status":"observations_pending_review","count":len(observations["observations"])})
        except Exception as exc:
            results.append({"index":index,"status":"failed","error_type":type(exc).__name__})
    summary={"eligible_count":len(items),"results":results,"status":"review_pending" if any(x["status"]=="observations_pending_review" for x in results) else ("blocked_or_failed" if items else "blocked_no_authorized_footage"),"publication_allowed":False}
    (output/"summary.json").write_text(json.dumps(summary,indent=2))
    print(summary["status"])
    return summary

if __name__=="__main__":
    run()
