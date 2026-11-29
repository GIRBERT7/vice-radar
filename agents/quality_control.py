import json
import subprocess
from pathlib import Path

def inspect(path):
    path=Path(path)
    errors=[]
    duration=None
    try:
        data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
        video=next((s for s in data["streams"] if s["codec_type"]=="video"),{})
        audio=next((s for s in data["streams"] if s["codec_type"]=="audio"),{})
        duration=float(data["format"]["duration"])
        if (video.get("width"),video.get("height"))!=(1080,1920): errors.append("Incorrect vertical resolution")
        if not audio: errors.append("Missing audio")
        timing_path=path.parent/"scene-timing.json"
        if timing_path.exists():
            timing=json.loads(timing_path.read_text())
            expected=sum(float(s["render_seconds"]) for s in timing)
            if abs(duration-expected)>max(0.5,len(timing)*0.12):
                errors.append("Rendered duration differs from scene timing")
            if any(float(s["render_seconds"])<float(s["voice_seconds"]) for s in timing):
                errors.append("Scene shorter than narration")
        if not 5<=duration<=180: errors.append("Duration outside project limits")
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True,capture_output=True)
    except (OSError,ValueError,TypeError,KeyError,subprocess.CalledProcessError) as exc:
        errors.append("Media inspection failed: "+str(exc))
    return {"technical_status":"FAIL" if errors else "PASS","errors":errors,"duration_seconds":duration,"editorial_status":"PENDING","rights_status":"PENDING","human_approval":False,"publication_allowed":False}

if __name__=="__main__":
    import sys
    report=inspect(sys.argv[1])
    Path("output/quality-report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    sys.exit(report["technical_status"]!="PASS")
