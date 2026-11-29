"""Fail closed when footage or documented permission is missing."""
import re
from pathlib import Path

def eligible(records, root):
    root=Path(root).resolve()
    result=[]
    for item in records:
        if item.get("reuse_permission")!="approved":
            continue
        if not item.get("permission_reference") or not item.get("source_url"):
            continue
        if not re.fullmatch(r"[a-f0-9]{64}",str(item.get("sha256",""))):
            continue
        path=(root/str(item.get("path",""))).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            continue
        result.append((path,item))
    return result
