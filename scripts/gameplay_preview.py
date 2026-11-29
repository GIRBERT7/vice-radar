"""Render a non-publishable preview from reviewed, authorized footage."""
import hashlib
import math
import subprocess
from pathlib import Path

def render(video, authorization, start, duration, output):
    video=Path(video)
    if authorization.get("reuse_permission")!="approved" or not authorization.get("permission_reference"):
        raise ValueError("Documented permission required")
    with video.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    if digest!=authorization.get("sha256"):
        raise ValueError("Footage identity mismatch")
    if not all(math.isfinite(x) for x in (start,duration)) or start<0 or not 1<=duration<=30:
        raise ValueError("Invalid segment")
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-nostdin","-y","-ss",str(start),"-i",str(video),"-t",str(duration),"-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30","-an","-c:v","libx264","-pix_fmt","yuv420p",str(output)],check=True,timeout=180)
    return {"preview":output.name,"publication_allowed":False,"audio_status":"not_mixed","editorial_status":"pending"}
