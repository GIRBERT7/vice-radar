"""Analyze scene transitions in authorized local footage, not semantic events."""
import argparse
import hashlib
import json
import subprocess
import re
from pathlib import Path

def analyze(video, authorization):
    video=Path(video)
    if authorization.get("reuse_permission")!="approved" or not authorization.get("permission_reference"):
        raise ValueError("Documented reuse permission required")
    digest=hashlib.sha256()
    with video.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):
            digest.update(chunk)
    if authorization.get("sha256")!=digest.hexdigest():
        raise ValueError("Authorization must match footage")
    result=subprocess.run(["ffmpeg","-hide_banner","-nostdin","-i",str(video),"-t","600","-vf","fps=5,scale=320:-2,select=gt(scene\\,0.3),showinfo","-an","-f","null","-"],capture_output=True,text=True,timeout=180,check=True)
    cuts=[float(x) for x in re.findall(r"pts_time:([0-9.]+)",result.stderr)]
    return {"scene_changes_seconds":cuts,"analysis_limit_seconds":600,"semantic_analysis_completed":False,"authenticity":"pending","publication_allowed":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video",type=Path)
    p.add_argument("authorization",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    result=analyze(a.video,json.loads(a.authorization.read_text()))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2))
