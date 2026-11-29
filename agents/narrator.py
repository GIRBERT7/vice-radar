"""Local open-source narration prototype."""
import argparse
from functools import lru_cache

@lru_cache(maxsize=1)
def spanish_pipeline():
    from kokoro import KPipeline
    return KPipeline(lang_code="e")
from pathlib import Path

def narrate(text, output, voice="em_alex"):
    import numpy as np
    import soundfile as sf
    if not text.strip() or len(text)>3000:
        raise ValueError("Expected a short narration script")
    pipeline=spanish_pipeline()
    chunks=[audio for _,_,audio in pipeline(text,voice=voice)]
    if not chunks:
        raise ValueError("No audio generated")
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    sf.write(output,np.concatenate(chunks),24000)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("script")
    p.add_argument("output")
    a=p.parse_args()
    narrate(Path(a.script).read_text(encoding="utf-8"),a.output)
