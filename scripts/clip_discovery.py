"""Discover candidate clips without downloading or automatically reusing them."""
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

QUERIES = [
    "GTA VI funny moments", "GTA 6 bugs glitches",
    "GTA VI random events NPC", "GTA 6 unexpected gameplay moments",
    "GTA VI vehicle physics gameplay", "GTA 6 easter eggs secrets",
    "GTA VI map exploration", "GTA 6 realistic details",
    "GTA VI weather gameplay", "GTA 6 viral gameplay clips",
    "GTA VI comparison GTA V", "GTA 6 new discoveries",
]
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def video_id(link):
    p = urllib.parse.urlparse(link)
    host = (p.hostname or "").lower()
    if p.scheme != "https":
        return None
    if host in ("youtube.com", "www.youtube.com", "m.youtube.com") and p.path == "/watch":
        ident = urllib.parse.parse_qs(p.query).get("v", [""])[0]
    elif host == "youtu.be":
        ident = p.path.lstrip("/").split("/")[0]
    elif host in ("youtube.com", "www.youtube.com", "m.youtube.com") and (
        p.path.startswith("/shorts/") or p.path.startswith("/live/")
    ):
        ident = p.path.strip("/").split("/")[1]
    else:
        return None
    return ident if VIDEO_ID.fullmatch(ident) else None


def extract_links(text):
    # Recognize URLs even when search engines wrap/escape them.
    text = text.replace("&amp;", "&").replace("\\u0026", "&")
    for match in re.findall(r'https?://[^\\s<>"\\\']+', text):
        yield urllib.parse.unquote(match.rstrip(").,;"))
    for match in re.findall(r'(?:https?%3A%2F%2F)(?:www\\.)?youtube\\.com[^\\s<>"\\\']+', text, flags=re.I):
        yield urllib.parse.unquote(match)


def retrieve(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ViceRadarResearch/1.0)"})
    with urllib.request.urlopen(req, timeout=12) as response:
        data = response.read(1000001)
    if len(data) > 1000000:
        raise ValueError("Response too large")
    return data


def discover(fetch=retrieve):
    items, errors, counts = {}, [], []
    for query in QUERIES:
        candidate_links = []
        # RSS can provide title + links; HTML fallback is only used for discovery.
        url = "https://www.bing.com/search?" + urllib.parse.urlencode({"q": query + " youtube", "format": "rss"})
        try:
            raw = fetch(url)
            root = ET.fromstring(raw)
            for entry in root.findall(".//item"):
                title = entry.findtext("title", "")
                link = entry.findtext("link", "")
                candidate_links.append((link, title))
                for embedded in extract_links(entry.findtext("description", "")):
                    candidate_links.append((embedded, title))
        except (OSError, ValueError, ET.ParseError) as exc:
            errors.append({"query": query, "method": "bing_rss", "error": type(exc).__name__})

        # If RSS returns only articles, extract video URLs from results as an alternative.
        if not any(video_id(link) for link, _ in candidate_links):
            html_url = "https://www.google.com/search?" + urllib.parse.urlencode({"q": query + " site:youtube.com/watch OR site:youtube.com/shorts"})
            try:
                page = fetch(html_url).decode("utf-8", errors="replace")
                candidate_links += [(link, query) for link in extract_links(page)]
            except (OSError, ValueError) as exc:
                errors.append({"query": query, "method": "google_html", "error": type(exc).__name__})

        found = 0
        for link, title in candidate_links:
            ident = video_id(link)
            if ident and ident not in items:
                items[ident] = {
                    "url": "https://www.youtube.com/watch?v=" + ident,
                    "title": title[:300],
                    "query": query,
                    "authenticity": "pending",
                    "reuse_permission": "pending",
                    "analysis": "pending",
                    "publication_allowed": False,
                }
                found += 1
        counts.append({"query": query, "new_candidates": found})
    return {
        "candidates": list(items.values()),
        "errors": errors,
        "search_diagnostics": counts,
        "status": "candidates_pending_authenticity_and_rights_review",
        "publication_allowed": False,
    }


if __name__ == "__main__":
    result = discover()
    Path("output").mkdir(exist_ok=True)
    Path("output/clip-candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Candidates:", len(result["candidates"]), "Errors:", len(result["errors"]))
    for entry in result["search_diagnostics"]:
        print(entry["new_candidates"], "-", entry["query"])
