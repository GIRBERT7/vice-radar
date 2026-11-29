from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, subprocess

W,H,FPS=720,1280,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK="#101b30"
def frame(t):
    im=Image.new("RGB",(W,H),"#faf8ef")
    d=ImageDraw.Draw(im)
    def text(s,y,size,color=INK):
        d.text((W/2,y),s,font=ImageFont.truetype(FONT,size),fill=color,anchor="mm")
    text("VICE RADAR",85,36)
    if t<3:
        p=min(1,t/0.45)
        scale=1-(1-p)**3+0.12*math.sin(p*math.pi)
        text("GTA VI",390,max(1,int(100*scale)))
        text("6 DESTINOS",560,max(1,int(75*scale)),"#008f83")
    elif t<6:
        u=t-3
        y=440+int(12*math.sin(u*5))
        d.ellipse((270,y-90,450,y+90),fill="#ffce60",outline=INK,width=8)
        for x in (330,390): d.ellipse((x-7,y-20,x+7,y-6),fill=INK)
        d.arc((335,y+10,385,y+60),0,180,fill=INK,width=7)
        d.line((360,y+90,360,y+320),fill=INK,width=12)
        d.line((360,y+150,210,y+90,170,y+20+int(25*math.sin(u*6))),fill=INK,width=12)
        d.line((360,y+150,520,y+80),fill=INK,width=12)
        d.line((250,y+440,360,y+320,470,y+440),fill=INK,width=12)
        text("¿SABÍAS QUE...?",230,55)
    else:
        u=t-6
        text("SEIS REGIONES",240,58)
        points=[(170,430),(360,430),(550,430),(170,780),(360,780),(550,780)]
        for i,(x,y) in enumerate(points):
            p=max(0,min(1,(u-i*.38)/.45))
            if p:
                d.arc((x-55,y-55,x+55,y+55),-90,-90+360*p,fill="#008f83",width=9)
                if p>=1: d.text((x,y),str(i+1),font=ImageFont.truetype(FONT,52),fill=INK,anchor="mm")
        text("ESQUEMA CONCEPTUAL",1030,32)
    return im

def main():
    out=Path("output");out.mkdir(exist_ok=True)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf","scale=1080:1920","-c:v","libx264","-pix_fmt","yuv420p",str(out/"explainer-demo.mp4")]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(9*FPS): p.stdin.write(frame(i/FPS).tobytes())
    finally:
        p.stdin.close()
        if p.wait()!=0: raise RuntimeError("Render failed")
if __name__=="__main__": main()
