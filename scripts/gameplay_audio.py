"""Mix original narration and synthesized transition effects into a silent preview."""
import subprocess
from pathlib import Path
from agents.narrator import narrate

def mix(preview, narration, output):
    if not isinstance(narration,str) or not narration.strip() or len(narration)>600:
        raise ValueError("Reviewed narration required")
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    voice=output.with_suffix(".wav")
    narrate(narration,voice)
    def duration(path):
        return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],text=True))
    seconds=duration(preview)
    if duration(voice)>seconds:
        raise ValueError("Narration exceeds preview duration")
    subprocess.run(["ffmpeg","-nostdin","-y","-i",str(preview),"-i",str(voice),"-f","lavfi","-i","sine=frequency=180:duration=0.22","-filter_complex","[1:a]apad[v];[2:a]afade=t=out:st=0.02:d=0.2,volume=0.10[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-t",str(seconds),str(output)],check=True,timeout=180)
    return {"preview":output.name,"publication_allowed":False,"editorial_status":"pending"}
