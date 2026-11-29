import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def generate(topic, destination):
    im=Image.new("RGB",(1280,720),"#101b30")
    d=ImageDraw.Draw(im)
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for y in range(720):
        d.line((0,y,1280,y),fill=(15+y//50,25+y//45,45+y//35))
    for radius in range(70,350,45):
        d.ellipse((980-radius,360-radius,980+radius,360+radius),outline="#306378",width=3)
    d.line((980,30,980,690),fill="#306378",width=3)
    d.line((680,360,1280,360),fill="#306378",width=3)
    d.arc((690,70,1270,650),20,100,fill="#65e2dd",width=12)
    d.rectangle((45,45,650,675),fill="#101b30")
    d.text((70,75),"VICE RADAR",font=ImageFont.truetype(font,36),fill="#65e2dd")
    d.text((70,145),"GTA VI",font=ImageFont.truetype(font,100),fill="white")
    for size in range(62,19,-2):
        face=ImageFont.truetype(font,size)
        lines=textwrap.wrap(topic.upper(),width=max(10,int(560/(size*.64))),break_long_words=True)
        label="\n".join(lines)
        bounds=d.multiline_textbbox((0,0),label,font=face,spacing=12)
        if bounds[2]-bounds[0]<=550 and bounds[3]-bounds[1]<=310:
            break
    else:
        raise ValueError("Thumbnail topic too long")
    d.multiline_text((70,285),label,font=face,fill="#ffce60",spacing=12)
    d.text((70,630),"CANAL INDEPENDIENTE",font=ImageFont.truetype(font,22),fill="white")
    im.save(destination,quality=90)

if __name__=="__main__":
    out=Path("output")
    plan=json.loads((out/"editorial-plan.json").read_text(encoding="utf-8"))
    generate(plan["topic"],out/"thumbnail.jpg")
