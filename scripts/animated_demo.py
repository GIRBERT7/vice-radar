from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

def main():
    out=Path("output"); out.mkdir(exist_ok=True)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    lines=["VICE RADAR","EXPLORA LEONIDA","MAPA Y CURIOSIDADES"]
    for i,line in enumerate(lines):
        im=Image.new("RGB",(1080,1920),(25,16,48)); d=ImageDraw.Draw(im)
        for r in range(480,40,-40):
            d.ellipse((540-r,850-r,540+r,850+r),outline=(70,100,125),width=3)
        d.line((60,850,1020,850),fill=(70,100,125),width=3)
        d.line((540,370,540,1330),fill=(70,100,125),width=3)
        x,y=[(340,650),(720,920),(440,1100)][i]
        d.ellipse((x-22,y-22,x+22,y+22),fill="#ffcf65")
        d.text((540,220),"VICE RADAR",font=ImageFont.truetype(font,68),anchor="mm",fill="white")
        d.text((540,1500),line,font=ImageFont.truetype(font,48),anchor="mm",fill="#ffcf65")
        d.text((540,1650),"GRAFICO CONCEPTUAL",font=ImageFont.truetype(font,32),anchor="mm",fill="white")
        im.save(out/f"scene{i}.png")
        subprocess.run(["ffmpeg","-y","-i",str(out/f"scene{i}.png"),"-vf","zoompan=z='1+0.0015*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=90:s=1080x1920:fps=30","-c:v","libx264","-pix_fmt","yuv420p","-t","3",str(out/f"scene{i}.mp4")],check=True)
    (out/"concat.txt").write_text("".join(f"file 'scene{i}.mp4'\n" for i in range(3)))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(out/"concat.txt"),"-c","copy",str(out/"animated-preview.mp4")],check=True)

if __name__=="__main__":
    main()
