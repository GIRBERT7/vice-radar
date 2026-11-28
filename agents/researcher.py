"""Collect public official RSS feeds configured by the operator."""
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

HOSTS = {"rockstargames.com", "www.rockstargames.com", "ir.take2games.com", "www.take2games.com"}
def allowed(url):
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in HOSTS and not p.username and not p.password

class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("Unapproved redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def collect(feed_urls):
    results = []
    opener = urllib.request.build_opener(OfficialRedirect())
    for url in feed_urls:
        if not allowed(url):
            raise ValueError("Unapproved source")
        with opener.open(url, timeout=15) as response:
            raw = response.read(1000001)
        if len(raw) > 1000000 or b"<!DOCTYPE" in raw.upper():
            raise ValueError("Unsupported feed")
        root = ET.fromstring(raw)
        for item in root.findall(".//item"):
            title = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            if allowed(link) and any(k in title.casefold() for k in ("gta vi", "gta 6", "grand theft auto vi")):
                results.append({"topic": title, "sources": [link], "verification": "pending", "published": item.findtext("pubDate", "")})
    return results
