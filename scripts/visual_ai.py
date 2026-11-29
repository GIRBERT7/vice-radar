"""Experimental visual descriptions, not verified gameplay facts."""
import json
from pathlib import Path

def describe_frames(folder):
    from transformers import AutoProcessor, AutoModelForVision2Seq
    from PIL import Image
    import torch
    model_id="HuggingFaceTB/SmolVLM-256M-Instruct"
    processor=AutoProcessor.from_pretrained(model_id)
    model=AutoModelForVision2Seq.from_pretrained(model_id,torch_dtype=torch.float32).eval()
    results=[]
    for path in sorted(Path(folder).glob("frame-*.jpg"))[:6]:
        with Image.open(path) as img:
            messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":"Describe the visible nonviolent environment and objects. Do not infer the game identity or unseen events."}]}]
            prompt=processor.apply_chat_template(messages,add_generation_prompt=True)
            inputs=processor(text=prompt,images=[img.convert("RGB")],return_tensors="pt")
            with torch.inference_mode():
                ids=model.generate(**inputs,max_new_tokens=64,do_sample=False)
            description=processor.batch_decode(ids[:,inputs["input_ids"].shape[1]:],skip_special_tokens=True)[0]
        results.append({"frame":path.name,"description":description,"verification":"pending"})
    return {"observations":results,"publication_allowed":False}

if __name__=="__main__":
    import sys
    folder=Path(sys.argv[1])
    (folder/"ai-observations.json").write_text(json.dumps(describe_frames(folder),indent=2))
