import json
from pathlib import Path

def build_queue(report):
    return {"pending_review":[{"url":x["url"],"reported_license":x.get("reported_license"),"reuse_permission":"pending","required_evidence":["original creator or rights holder","license scope","authorized footage file"],"publication_allowed":False} for x in report.get("results",[]) if x.get("license_status")=="cc_candidate" and x.get("lookup_status")=="completed"],"publication_allowed":False}

if __name__=="__main__":
    p=Path("output")
    q=build_queue(json.loads((p/"clip-license-report.json").read_text()))
    (p/"clip-rights-queue.json").write_text(json.dumps(q,indent=2))
    print("Pending rights review:",len(q["pending_review"]))
