import json
import subprocess
from pathlib import Path

def inspect(path):
    path=Path(path)
    errors=[]
    try:
        data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
        video=next((s for s in data["streams"] if s["codec_type"]=="video"),{})
        audio=next((s for s in data["streams"] if s["codec_type"]=="audio"),{})
        duration=float(data["format"]["duration"])
        if (video.get("width"),video.get("height"))!=(1080,1920): errors.append("Incorrect vertical resolution")
        if not audio: errors.append("Missing audio")
        if not 5<=duration<=180: errors.append("Duration outside project limits")
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True,capture_output=True)
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as exc:
        errors.append("Media inspection failed: "+str(exc))
    return {"technical_status":"FAIL" if errors else "PASS","errors":errors,"editorial_status":"PENDING","rights_status":"PENDING","human_approval":False,"publication_allowed":False}

if __name__=="__main__":
    import sys
    report=inspect(sys.argv[1])
    Path("output/quality-report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    sys.exit(report["technical_status"]!="PASS")
