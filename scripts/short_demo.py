from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont
from agents.narrator import narrate

def main():
    out=Path("output"); out.mkdir(exist_ok=True)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    scenes=[
        ("¿CONOCES LEONIDA?", "Vice City no es el único lugar presentado por Rockstar para GTA seis."),
        ("MÁS ALLÁ DE VICE CITY", "Leonida también incluye regiones como los Cayos de Leonida y el parque nacional Monte Kalaga."),
        ("¿DÓNDE EMPEZARÍAS?", "¿Qué región te gustaría explorar primero? Esto es Vice Radar.")
    ]
    for i,(title,spoken) in enumerate(scenes):
        im=Image.new("RGB",(1080,1920),(24,16,45)); d=ImageDraw.Draw(im)
        for r in range(100,490,65):
            d.ellipse((540-r,820-r,540+r,820+r),outline=(45,105,125),width=4)
        x,y=[(340,650),(720,920),(440,1100)][i]
        d.ellipse((x-25,y-25,x+25,y+25),fill="#ffce60")
        d.text((540,180),"VICE RADAR",font=ImageFont.truetype(font,64),anchor="mm",fill="white")
        d.text((540,1350),title,font=ImageFont.truetype(font,43),anchor="mm",fill="#ffce60")
        import textwrap
        d.multiline_text((540,1510),"\n".join(textwrap.wrap(spoken,34)),font=ImageFont.truetype(font,40),anchor="mm",align="center",fill="white",spacing=12)
        d.text((540,1780),"GRÁFICO CONCEPTUAL · NO ES EL MAPA REAL",font=ImageFont.truetype(font,23),anchor="mm",fill="white")
        im.save(out/f"card{i}.png")
        narrate(spoken,out/f"audio{i}.wav",voice="em_santa")
        subprocess.run(["ffmpeg","-nostdin","-y","-loop","1","-i",str(out/f"card{i}.png"),"-i",str(out/f"audio{i}.wav"),"-vf","zoompan=z='min(1.06,1+0.0004*on)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-shortest",str(out/f"part{i}.mp4")],check=True)
    (out/"parts.txt").write_text("".join(f"file 'part{i}.mp4'\n" for i in range(len(scenes))))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(out/"parts.txt"),"-c","copy",str(out/"short-preview.mp4")],check=True)

if __name__=="__main__":
    main()
