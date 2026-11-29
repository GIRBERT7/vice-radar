import json
from pathlib import Path
from agents.license_review import classify

def scan(items, lookup):
    results=[]
    for item in items[:12]:
        try:
            metadata=lookup(item["url"]) or {}
            row=classify({**item,"license":metadata.get("license")})
            row["lookup_status"]="completed"
        except Exception as exc:
            row=classify(item)
            row["lookup_status"]="failed"
            row["error_type"]=type(exc).__name__
        results.append(row)
    return {"results":results,"publication_allowed":False}

if __name__=="__main__":
    from yt_dlp import YoutubeDL
    def lookup(url):
        with YoutubeDL({"quiet":True,"skip_download":True,"noplaylist":True,"socket_timeout":8,"retries":0}) as client:
            return client.extract_info(url,download=False)
    items=json.loads(Path("output/clip-shortlist.json").read_text())["shortlist"]
    report=scan(items,lookup)
    Path("output/clip-license-report.json").write_text(json.dumps(report,indent=2))
    print("License candidates:",sum(x["license_status"]=="cc_candidate" for x in report["results"]))
