from pathlib import Path
from agents.narrator import narrate
from agents.producer import render
from PIL import Image, ImageDraw, ImageFont

def main():
    out=Path("output")
    out.mkdir(exist_ok=True)
    im=Image.new("RGB",(1080,1920),(32,18,55))
    d=ImageDraw.Draw(im)
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",64)
    d.text((540,700),"VICE RADAR",font=font,anchor="mm",fill="white")
    d.text((540,850),"GTA VI",font=font,anchor="mm",fill="#ffcf65")
    im.save(out/"cover.png")
    narrate("Bienvenidos a Vice Radar. Aquí exploraremos el mapa, las curiosidades y los detalles de GTA seis. Nada escapa al radar.",out/"voice.wav")
    render(out/"cover.png",out/"voice.wav",out/"preview.mp4")

if __name__=="__main__":
    main()
