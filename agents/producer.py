"""Render a vertical preview from an authorized still and narration."""
import subprocess
from pathlib import Path

def render(image,audio,output):
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-nostdin","-y","-loop","1","-i",str(image),"-i",str(audio),
        "-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
        "-r","30","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(output)],check=True)
