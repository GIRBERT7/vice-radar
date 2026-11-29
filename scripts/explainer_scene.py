from PIL import Image, ImageDraw, ImageFont
import math, textwrap, subprocess
from functools import lru_cache

@lru_cache(maxsize=64)
def font(size):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",size)

def frame(scene,t,duration,index):
    im=Image.new("RGB",(720,1280),"#faf8ef")
    d=ImageDraw.Draw(im)
    ink="#101b30"; teal="#008f83"
    d.text((360,90),"VICE RADAR",font=font(36),fill=ink,anchor="mm")
    p=min(1,t/.5)
    scale=max(.1,1-(1-p)**3+.15*math.sin(p*math.pi))
    lines=textwrap.wrap(scene["caption"],20)
    size=min(56,max(16, int(220/max(1,len(lines)))))
    d.multiline_text((360,270),"\n".join(lines),font=font(max(1,int(size*scale))),fill=ink,anchor="mm",align="center")
    if scene["visual"]=="original_abstract_map":
        for j in range(6):
            x=160+j%3*200;y=560+j//3*220
            q=max(0,min(1,(t-j*.25)/.5))
            if q:
                d.arc((x-60,y-60,x+60,y+60),-90,-90+360*q,fill=teal,width=9)
                if q>=1:d.text((x,y),str(j+1),font=font(48),fill=ink,anchor="mm")
        d.text((360,930),"ESQUEMA CONCEPTUAL",font=font(28),fill=ink,anchor="mm")
    elif scene["visual"]=="original_radar":
        y=580+int(12*math.sin(t*5))
        d.ellipse((270,y-90,450,y+90),fill="#ffce60",outline=ink,width=8)
        for x in (330,390):d.ellipse((x-7,y-20,x+7,y-6),fill=ink)
        d.arc((335,y+10,385,y+60),0,180,fill=ink,width=7)
        d.line((360,y+90,360,y+260),fill=ink,width=12)
        d.line((360,y+130,200,y+30+int(40*math.sin(t*5))),fill=ink,width=12)
        d.line((360,y+130,520,y+60),fill=ink,width=12)
        d.line((260,y+380,360,y+260,460,y+380),fill=ink,width=12)
    else:
        d.text((360,650),f"{index+1:02d}",font=font(max(1,int(240*scale))),fill=teal,anchor="mm")
        d.line((100,820,100+int(520*p),820),fill=teal,width=12)
    return im

def render_visual(scene,duration,index,path):
    fps=30
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r",str(fps),"-i","-","-an","-vf","scale=1080:1920","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p",str(path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(math.ceil(duration*fps)):
            proc.stdin.write(frame(scene,i/fps,duration,index).tobytes())
    finally:
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError("Animation render failed")
