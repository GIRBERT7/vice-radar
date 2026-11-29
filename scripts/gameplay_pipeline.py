import json
import subprocess
from pathlib import Path
from agents.clip_intake import eligible
from scripts.gameplay_preview import render
from scripts.gameplay_audio import mix
from agents.quality_control import inspect

def run():
    root=Path(".")
    out=root/"output/gameplay"
    out.mkdir(parents=True,exist_ok=True)
    records=json.loads(Path("config/authorized_clips.json").read_text())
    items=eligible(records,root)
    report={"status":"blocked_no_reviewed_gameplay","publication_allowed":False,"results":[]}
    for video,item in items[:2]:
        if item.get("editorial_review")!="approved" or item.get("authenticity")!="verified" or item.get("age_appropriate_review")!="approved":
            continue
        plan=item.get("reviewed_segment",{})
        narration=plan.get("narration","")
        if not narration.strip(): continue
        folder=out/str(len(report["results"]))
        folder.mkdir(exist_ok=True)
        render(video,item,float(plan["start"]),float(plan["duration"]),folder/"silent.mp4")
        mix(folder/"silent.mp4",narration,folder/"audio.mp4")
        words=narration.split()
        groups=[" ".join(words[i:i+4]) for i in range(0,len(words),4)]
        seconds=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(folder/"audio.wav")],text=True))
        def stamp(t):
            ms=round(t*1000)
            return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
        captions=[]
        for i,g in enumerate(groups):
            captions.append(f"{i+1}\n{stamp(seconds*i/len(groups))} --> {stamp(seconds*(i+1)/len(groups))}\n{g}\n")
        (folder/"captions.srt").write_text("\n".join(captions),encoding="utf-8")
        subprocess.run(["ffmpeg","-y","-i",str(folder/"audio.mp4"),"-vf",f"subtitles={folder}/captions.srt:force_style='FontName=DejaVu Sans,FontSize=18,Outline=2,Alignment=2,MarginV=45'","-c:v","libx264","-c:a","copy",str(folder/"preview.mp4")],check=True,timeout=180)
        quality=inspect(folder/"preview.mp4")
        report["results"].append({"file":str(folder/"preview.mp4"),"quality":quality,"publication_allowed":False})
    if report["results"]: report["status"]="pending_final_review"
    (out/"summary.json").write_text(json.dumps(report,indent=2))
    print(report["status"])
if __name__=="__main__":
    run()
