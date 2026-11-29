"""Bind review decisions to exact video bytes; never authorize publishing."""
import hashlib
from pathlib import Path

def fingerprint(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):
            h.update(chunk)
    return h.hexdigest()

def review_record(video, report):
    return {"video_sha256":fingerprint(video),
            "technical_status":report.get("technical_status","PENDING"),
            "editorial_status":"PENDING","rights_status":"PENDING",
            "human_approval":False,"publication_allowed":False}

def matches_video(record,video):
    return record.get("video_sha256")==fingerprint(video)
