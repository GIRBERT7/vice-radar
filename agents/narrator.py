"""Local open-source narration prototype."""
import argparse
import re
from functools import lru_cache

@lru_cache(maxsize=1)
def spanish_pipeline():
    from kokoro import KPipeline
    return KPipeline(lang_code="e")
from pathlib import Path

def spoken_text(text):
    replacements = {"GTA VI":"ge te a seis","GTA 6":"ge te a seis","Vice Radar":"Vais Radar"}
    for original, spoken in replacements.items():
        text=re.sub(r"\b"+re.escape(original)+r"\b",spoken,text,flags=re.IGNORECASE)
    return text

def narrate(text, output, voice="em_alex", speed=0.96):
    import numpy as np
    import soundfile as sf
    if not text.strip() or len(text)>3000:
        raise ValueError("Expected a short narration script")
    pipeline=spanish_pipeline()
    if not 0.85 <= speed <= 1.15:
        raise ValueError("Narration speed outside supported range")
    chunks=[np.asarray(audio,dtype=np.float32) for _,_,audio in pipeline(spoken_text(text),voice=voice,speed=speed)]
    if not chunks:
        raise ValueError("No audio generated")
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    pause=np.zeros(2880,dtype=np.float32)
    combined=np.concatenate([part for i,chunk in enumerate(chunks) for part in ([pause,chunk] if i else [chunk])])
    peak=float(np.max(np.abs(combined)))
    if peak>0:
        combined=combined*(0.85/peak)
    sf.write(output,combined,24000)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("script")
    p.add_argument("output")
    a=p.parse_args()
    narrate(Path(a.script).read_text(encoding="utf-8"),a.output)
