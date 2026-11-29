import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path

def discover():
    queries=["GTA VI funny moments","GTA 6 bugs glitches","GTA VI random events NPC","GTA 6 unexpected gameplay moments","GTA VI vehicle physics gameplay","GTA 6 easter eggs secrets","GTA VI map exploration","GTA 6 realistic details","GTA VI weather gameplay","GTA 6 viral gameplay clips","GTA VI comparison GTA V","GTA 6 new discoveries"]
    items={}; errors=[]
    for query in queries:
        url="https://www.bing.com/search?"+urllib.parse.urlencode({"q":query+" site:youtube.com/watch","format":"rss"})
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"ViceRadarResearch/1.0"})
            with urllib.request.urlopen(req,timeout=15) as response:
                raw=response.read(1000001)
            if len(raw)>1000000 or b"<!DOCTYPE" in raw.upper(): raise ValueError("Unsupported response")
            for item in ET.fromstring(raw).findall(".//item"):
                link=item.findtext("link","")
                p=urllib.parse.urlparse(link)
                if p.scheme!="https" or p.hostname not in ("www.youtube.com","youtube.com") or p.path!="/watch": continue
                key=urllib.parse.parse_qs(p.query).get("v",[""])[0]
                if not key: continue
                items[key]={"url":"https://www.youtube.com/watch?v="+urllib.parse.quote(key),"title":item.findtext("title","")[:300],"query":query,"authenticity":"pending","reuse_permission":"pending","analysis":"pending","publication_allowed":False}
        except (OSError,ValueError,ET.ParseError) as e:
            errors.append({"query":query,"error":type(e).__name__})
    return {"candidates":list(items.values()),"errors":errors,"publication_allowed":False}
if __name__=="__main__":
    result=discover()
    Path("output").mkdir(exist_ok=True)
    Path("output/clip-candidates.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Candidates:",len(result["candidates"]),"Errors:",len(result["errors"]))
