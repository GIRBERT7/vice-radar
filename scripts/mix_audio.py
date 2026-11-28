"""Mix an original synthesized ambient bed with an existing narrated preview."""
from pathlib import Path
import subprocess
import math
import wave
import struct

def main():
    out=Path("output")
    src=out/"short-preview.mp4"
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(src)]))
    rate=24000
    with wave.open(str(out/"ambient.wav"),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        for start in range(0,int(duration*rate),rate):
            buf=bytearray()
            for i in range(start,min(start+rate,int(duration*rate))):
                t=i/rate
                env=max(0,min(1,t/1.5,(duration-t)/1.5))
                v=env*(0.045*math.sin(2*math.pi*110*t)+0.025*math.sin(2*math.pi*164.81*t)*(0.6+0.4*math.sin(2*math.pi*0.3*t)))
                buf.extend(struct.pack("<h",int(v*32767)))
            f.writeframes(buf)
    subprocess.run(["ffmpeg","-y","-i",str(src),"-i",str(out/"ambient.wav"),"-filter_complex","[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac",str(out/"short-with-ambient.mp4")],check=True)

if __name__=="__main__":
    main()
