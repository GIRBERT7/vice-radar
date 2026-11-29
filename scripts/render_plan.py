import json, sys, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from agents.scene_plan import validate
from agents.narrator import narrate
from scripts.explainer_scene import render_visual

def render(plan):
    scenes=validate(plan)["scenes"]
    out=Path("output"); out.mkdir(exist_ok=True)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    timing=[]
    for i,s in enumerate(scenes):
        im=Image.new("RGB",(1080,1920),(18,14,35)); d=ImageDraw.Draw(im)
        for y in range(1920):
            t=y/1920
            d.line((0,y,1080,y),fill=(int(12+26*t),int(20+5*t),int(38+18*t)))
        if s["visual"]=="original_typography":
            for k in range(5):
                d.line((80,480+k*100,1000,650+k*100),fill=(45,75,105),width=3)
            d.text((540,820),f"{i+1:02d}",font=ImageFont.truetype(font,260),anchor="mm",fill="#65e2dd")
        elif s["visual"]=="original_abstract_map":
            for x in range(100,1000,90):
                d.line((x,400,x,1200),fill="#29465b",width=2)
            for y in range(400,1201,90):
                d.line((100,y,990,y),fill="#29465b",width=2)
            polygon=[(210,480),(610,420),(870,620),(730,830),(820,1080),(470,1160),(260,930),(330,710)]
            d.polygon(polygon,fill="#254b60",outline="#65e2dd",width=6)
            d.text((540,1240),"MAPA ABSTRACTO",font=ImageFont.truetype(font,32),anchor="mm",fill="white")
        else:
            for r in range(80,490,60):
                d.ellipse((540-r,820-r,540+r,820+r),outline=(45,105,125),width=4)
            d.line((540,340,540,1300),fill="#347f91",width=3)
            d.line((60,820,1020,820),fill="#347f91",width=3)
            d.arc((110,390,970,1250),start=35+i*35,end=110+i*35,fill="#65e2dd",width=14)
        d.rectangle((80,1550,1000,1560),fill="#35465e")
        d.rectangle((80,1550,80+int(920*(i+1)/len(scenes)),1560),fill="#65e2dd")
        d.text((540,200),"VICE RADAR",font=ImageFont.truetype(font,64),anchor="mm",fill="white")
        d.multiline_text((540,1350),"\n".join(textwrap.wrap(s["caption"],24)),font=ImageFont.truetype(font,48),anchor="mm",align="center",fill="#ffce60")
        d.text((540,1780),"ILUSTRACIÓN CONCEPTUAL",font=ImageFont.truetype(font,28),anchor="mm",fill="white")
        im.save(out/f"plan{i}.png")
        narrate(s["narration"],out/f"plan{i}.wav",voice=plan.get("voice","em_santa"))
        voice_seconds=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(out/f"plan{i}.wav")]))
        duration=max(voice_seconds+0.35,min(float(s["seconds"]),voice_seconds+1.2))
        timing.append({"scene":i,"planned_seconds":s["seconds"],"voice_seconds":voice_seconds,"render_seconds":duration})
        motion={"zoom":"min(1.12,1+0.0006*on)","pan":"1.12","pulse":"1.05+0.025*sin(on/12)","slide":"1.12"}[s["motion"]]
        x="(iw-iw/zoom)*(0.5+0.45*sin(on/100))" if s["motion"] in ("pan","slide") else "iw/2-iw/zoom/2"
        vf=f"zoompan=z='{motion}':x='{x}':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
        animated=out/f"animated{i}.mp4"
        render_visual(s,duration,i,animated)
        vf="null"
        # Accent line and per-scene fades, independent of camera motion.
        vf += ",drawbox=x=90:y=310:w=900:h=4:color=0x65e2dd@0.6:t=fill"
        vf += ",fade=t=in:st=0:d=0.18"
        vf += f",fade=t=out:st={max(0,duration-0.18):.3f}:d=0.18"
        # Phrase captions timed proportionally to the narration, not word alignment.
        words=s["narration"].split()
        groups=[words[j:j+5] for j in range(0,len(words),5)]
        def stamp(t):
            ms=round(t*1000)
            return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
        cues=[]
        offset=0
        for k,group in enumerate(groups):
            start=voice_seconds*offset/len(words)
            offset+=len(group)
            end=voice_seconds*offset/len(words)
            cues.append(f"{k+1}\n{stamp(start)} --> {stamp(end)}\n{' '.join(group)}\n")
        subtitle=out/f"plan{i}.srt"
        subtitle.write_text("\n".join(cues),encoding="utf-8")
        vf += f",subtitles={subtitle}:force_style='FontName=DejaVu Sans,FontSize=17,Alignment=2,MarginV=48,Outline=2,Shadow=0'"
        subprocess.run(["ffmpeg","-y","-i",str(animated),"-i",str(out/f"plan{i}.wav"),"-vf",vf,"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-af","apad","-t",str(duration),str(out/f"plan{i}.mp4")],check=True)
    (out/"scene-timing.json").write_text(json.dumps(timing,indent=2))
    (out/"plan-concat.txt").write_text("".join(f"file 'plan{i}.mp4'\n" for i in range(len(scenes))))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(out/"plan-concat.txt"),"-c","copy",str(out/"short-preview.mp4")],check=True)

if __name__=="__main__":
    render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
