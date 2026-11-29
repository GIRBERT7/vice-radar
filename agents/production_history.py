"""Create a public-safe production manifest without credentials or media."""
import json
import os
from pathlib import Path

def manifest(review, run_id):
    digest=review["video_sha256"]
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Invalid video digest")
    if not str(run_id).isdigit():
        raise ValueError("Invalid run identifier")
    return {"run_id":str(run_id),"video_sha256":digest,
            "technical_status":"PASS" if review.get("technical_status")=="PASS" else "PENDING",
            "publication_allowed":False}

if __name__=="__main__":
    p=Path("output")
    review=json.loads((p/"review-record.json").read_text())
    (p/"production-manifest.json").write_text(json.dumps(manifest(review,os.environ["GITHUB_RUN_ID"]),indent=2))
