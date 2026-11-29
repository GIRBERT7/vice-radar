import json, sys, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from agents.scene_plan import validate
from agents.narrator import narrate

def render(plan):
    scenes=validate(plan)["scenes"]
    out=Path("output"); out.mkdir(exist_ok=True)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    timing=[]
    for i,s in enumerate(scenes):
        im=Image.new("RGB",(1080,1920),(18,14,35)); d=ImageDraw.Draw(im)
        for r in range(80,490,60):
            d.ellipse((540-r,820-r,540+r,820+r),outline=(45,105,125),width=4)
        d.text((540,200),"VICE RADAR",font=ImageFont.truetype(font,64),anchor="mm",fill="white")
        d.multiline_text((540,1350),"\n".join(textwrap.wrap(s["caption"],24)),font=ImageFont.truetype(font,48),anchor="mm",align="center",fill="#ffce60")
        d.text((540,1780),"ILUSTRACIÓN CONCEPTUAL",font=ImageFont.truetype(font,28),anchor="mm",fill="white")
        im.save(out/f"plan{i}.png")
        narrate(s["narration"],out/f"plan{i}.wav",voice="em_santa")
        voice_seconds=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(out/f"plan{i}.wav")]))
        duration=max(float(s["seconds"]),voice_seconds+0.15)
        timing.append({"scene":i,"planned_seconds":s["seconds"],"voice_seconds":voice_seconds,"render_seconds":duration})
        motion={"zoom":"min(1.12,1+0.0006*on)","pan":"1.12","pulse":"1.05+0.025*sin(on/12)","slide":"1.12"}[s["motion"]]
        x="(iw-iw/zoom)*(0.5+0.45*sin(on/100))" if s["motion"] in ("pan","slide") else "iw/2-iw/zoom/2"
        vf=f"zoompan=z='{motion}':x='{x}':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
        subprocess.run(["ffmpeg","-y","-loop","1","-i",str(out/f"plan{i}.png"),"-i",str(out/f"plan{i}.wav"),"-vf",vf,"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-af","apad","-t",str(duration),str(out/f"plan{i}.mp4")],check=True)
    (out/"scene-timing.json").write_text(json.dumps(timing,indent=2))
    (out/"plan-concat.txt").write_text("".join(f"file 'plan{i}.mp4'\n" for i in range(len(scenes))))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(out/"plan-concat.txt"),"-c","copy",str(out/"short-preview.mp4")],check=True)

if __name__=="__main__":
    render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
