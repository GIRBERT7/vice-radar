"""Prepare visual review evidence from authorized footage only."""
import argparse
import json
import subprocess
from pathlib import Path
from scripts.clip_analyzer import analyze

def prepare(video, authorization, output):
    report=analyze(video,authorization)
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    times=sorted(set([0.0]+report["scene_changes_seconds"]))[:24]
    frames=[]
    for i,t in enumerate(times):
        target=output/f"frame-{i:03d}.jpg"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-ss",str(t),"-i",str(video),"-frames:v","1","-vf","scale=640:-2",str(target)],check=True,timeout=30)
        if target.exists():
            frames.append({"seconds":t,"file":target.name})
    report.update({"frames":frames,"status":"awaiting_semantic_review","publication_allowed":False})
    (output/"visual-review.json").write_text(json.dumps(report,indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video",type=Path)
    p.add_argument("authorization",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    prepare(a.video,json.loads(a.authorization.read_text()),a.output)
