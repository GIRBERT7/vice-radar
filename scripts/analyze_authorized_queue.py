import json
from pathlib import Path
from agents.clip_intake import eligible
from scripts.clip_review_pipeline import prepare

def run(root=Path(".")):
    records=json.loads((root/"config/authorized_clips.json").read_text())
    items=eligible(records,root)
    output=root/"output/authorized-analysis"
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    for index,(video,authorization) in enumerate(items[:2]):
        try:
            report=prepare(video,authorization,output/str(index))
            results.append({"index":index,"status":report["status"]})
        except Exception as exc:
            results.append({"index":index,"status":"failed","error_type":type(exc).__name__})
    summary={"eligible_count":len(items),"results":results,"status":"review_pending" if items else "blocked_no_authorized_footage","publication_allowed":False}
    (output/"summary.json").write_text(json.dumps(summary,indent=2))
    print(summary["status"])
    return summary

if __name__=="__main__":
    run()
