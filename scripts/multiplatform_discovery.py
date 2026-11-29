"""Discover links only; no media downloads or permission assumptions."""
import json
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode, urlparse
import xml.etree.ElementTree as ET

SOURCES = {"reddit":"reddit.com","twitch":"twitch.tv","instagram":"instagram.com","tiktok":"tiktok.com","rockstar":"rockstargames.com","x":"x.com"}
TOPICS = ["GTA 6 scenery", "GTA VI map details", "GTA 6 weather", "GTA VI environmental discoveries"]
PATH_HINTS = {"reddit":("/comments/",), "twitch":("/clip/","/videos/"), "instagram":("/reel/","/p/"), "tiktok":("/video/",), "x":("/status/",), "rockstar":("/VI","/videos/")}
def link_kind(platform, path):
    if platform == "reddit" and "/comments/" in path:
        return "community_post"
    if platform == "x" and "/status/" in path:
        return "social_post"
    if platform == "rockstar":
        return "official_page"
    if platform == "instagram" and "/p/" in path:
        return "social_post"
    return "possible_video" if any(h in path for h in PATH_HINTS[platform]) else "other_page"


def collect():
    leads, diagnostics = {}, []
    for platform, domain in SOURCES.items():
        for topic in TOPICS:
            try:
                url = "https://www.bing.com/search?" + urlencode({"q":f"site:{domain} {topic}","format":"rss"})
                with urlopen(Request(url,headers={"User-Agent":"ViceRadarResearch/1.0"}),timeout=8) as response:
                    root = ET.fromstring(response.read(1000000))
                count = 0
                for item in root.findall(".//item"):
                    link = item.findtext("link","")
                    parsed = urlparse(link)
                    host = parsed.hostname or ""
                    if parsed.scheme != "https" or not (host == domain or host.endswith("."+domain)):
                        continue
                    kind = link_kind(platform, parsed.path)
                    if kind == "other_page":
                        continue
                    if link not in leads:
                        leads[link] = {"platform":platform,"kind":kind,"url":link,"title":item.findtext("title","")[:300],"topic":topic,"authenticity":"pending","reuse_permission":"pending","publication_allowed":False}
                        count += 1
                diagnostics.append({"platform":platform,"topic":topic,"new_leads":count,"status":"ok" if count else "no_new_leads"})
            except Exception as exc:
                diagnostics.append({"platform":platform,"topic":topic,"status":"failed","error_type":type(exc).__name__})
    for kind in sorted({item["kind"] for item in leads.values()}):
        print("Lead type:",kind,sum(item["kind"]==kind for item in leads.values()))
    return {"leads":list(leads.values()),"diagnostics":diagnostics,"publication_allowed":False}

if __name__ == "__main__":
    result=collect()
    Path("output").mkdir(exist_ok=True)
    Path("output/multiplatform-leads.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Cross-platform leads:",len(result["leads"]))
    for row in result["diagnostics"]:
        print(row)
