"""Collect public official RSS feeds configured by the operator."""
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

HOSTS = {"rockstargames.com", "www.rockstargames.com", "ir.take2games.com", "www.take2games.com"}
def allowed(url):
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in HOSTS and not p.username and not p.password

MEDIA_HOSTS={"www.ign.com","ign.com","www.gamespot.com","www.gamesradar.com","rockstarintel.com","www.gtabase.com","gtaforums.com","www.reddit.com"}
DISCOVERY_PAGES=["https://www.ign.com/games/grand-theft-auto-vi","https://www.gamesradar.com/gta-6/","https://rockstarintel.com/","https://www.gtabase.com/gta-6/"]
def discovery_allowed(url):
    p=urlparse(url)
    return allowed(url) or (p.scheme=="https" and p.hostname in MEDIA_HOSTS and not p.username and not p.password)
def source_kind(url):
    return "official" if allowed(url) else ("community" if urlparse(url).hostname in {"gtaforums.com","www.reddit.com"} else "specialist_media")

class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not discovery_allowed(newurl):
            raise ValueError("Unapproved redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def collect(feed_urls):
    results = []
    opener = urllib.request.build_opener(OfficialRedirect())
    for url in feed_urls:
        if not discovery_allowed(url):
            raise ValueError("Unapproved source")
        with opener.open(url, timeout=15) as response:
            raw = response.read(1000001)
        if len(raw) > 1000000 or b"<!DOCTYPE" in raw.upper():
            raise ValueError("Unsupported feed")
        root = ET.fromstring(raw)
        for item in root.findall(".//item"):
            title = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            if discovery_allowed(link) and any(k in title.casefold() for k in ("gta vi", "gta 6", "grand theft auto vi")):
                results.append({"topic": title, "sources": [link], "verification": "pending", "published": item.findtext("pubDate", "")})
    return results

from html.parser import HTMLParser
from urllib.parse import urljoin

class OfficialLinks(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base=base
        self.href=None
        self.parts=[]
        self.results=[]
    def handle_starttag(self, tag, attrs):
        if tag=="a":
            self.href=dict(attrs).get("href")
            self.parts=[]
    def handle_data(self, data):
        if self.href:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag=="a" and self.href:
            link=urljoin(self.base,self.href)
            title=" ".join(" ".join(self.parts).split())
            if allowed(link) and any(k in title.casefold() for k in ("gta vi","gta 6","grand theft auto vi")):
                self.results.append({"topic":title[:300],"sources":[link],"verification":"pending"})
            self.href=None

def collect_pages(urls):
    opener=urllib.request.build_opener(OfficialRedirect())
    results=[]
    errors=[]
    for url in urls:
        if not discovery_allowed(url):
            raise ValueError("Unapproved source")
        try:
            with opener.open(url,timeout=15) as response:
                raw=response.read(2000001)
                base=response.geturl()
            if len(raw)>2000000:
                raise ValueError("Page too large")
            parser=OfficialLinks(base)
            parser.feed(raw.decode("utf-8",errors="replace"))
            results.extend(parser.results)
            if not parser.results:
                errors.append({"source":url,"status":"no_matching_links"})
        except (OSError,ValueError) as exc:
            errors.append({"source":url,"status":type(exc).__name__})
    unique={x["sources"][0]:x for x in results}
    for candidate in unique.values():
        candidate["source_kind"]=source_kind(candidate["sources"][0])
    return list(unique.values()),errors

class SourceMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.description=""
    def handle_starttag(self,tag,attrs):
        if tag=="meta":
            a=dict(attrs)
            if a.get("name","").lower()=="description" or a.get("property")=="og:description":
                self.description=a.get("content") or self.description

def inspect_sources(candidates, limit=5):
    opener=urllib.request.build_opener(OfficialRedirect())
    for candidate in candidates[:limit]:
        url=candidate["sources"][0]
        if not discovery_allowed(url):
            continue
        try:
            with opener.open(url,timeout=10) as response:
                raw=response.read(2000001)
                final=response.geturl()
            if len(raw)>2000000:
                raise ValueError("Page too large")
            parser=SourceMetadata()
            parser.feed(raw.decode("utf-8",errors="replace"))
            candidate["source_metadata"]={"url":final,"description_excerpt":" ".join(parser.description.split()[:20]),"status":"pending_review"}
        except (OSError,ValueError) as exc:
            candidate["source_metadata"]={"url":url,"status":type(exc).__name__}
    return candidates
