"""Discover GTA VI video candidates using yt-dlp metadata search, without downloading footage.

Search results are unverified leads, never permission to reuse clips.
"""
import json
import re
from pathlib import Path

QUERIES = [
    "GTA VI scenery creative commons",
    "GTA VI map exploration creative commons",
    "GTA VI landscapes CC BY",
    "GTA VI weather creative commons",
    "GTA VI funny moments",
    "GTA 6 bugs glitches",
    "GTA VI random events NPC",
    "GTA 6 unexpected gameplay moments",
    "GTA VI vehicle physics gameplay",
    "GTA 6 easter eggs secrets",
    "GTA VI map exploration",
    "GTA 6 realistic details",
    "GTA VI weather gameplay",
    "GTA 6 viral gameplay clips",
    "GTA VI comparison GTA V",
    "GTA 6 new discoveries",
]
ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def candidate(entry, query):
    """Extract an actual YouTube video reference from search metadata."""
    if not isinstance(entry, dict):
        return None
    ident = entry.get("id")
    if not isinstance(ident, str) or not ID.fullmatch(ident):
        return None
    title = str(entry.get("title") or "").strip()
    if not title:
        return None
    return {
        "video_id": ident,
        "url": "https://www.youtube.com/watch?v=" + ident,
        "title": title[:300],
        "uploader": str(entry.get("uploader") or entry.get("channel") or "")[:160],
        "duration_seconds": entry.get("duration") if isinstance(entry.get("duration"), (int, float)) else None,
        "query": query,
        "authenticity": "pending",
        "reuse_permission": "pending",
        "analysis": "pending",
        "publication_allowed": False,
    }


def discover(search=None, queries=QUERIES):
    if search is None:
        from yt_dlp import YoutubeDL
        # Searches metadata only. Never download source videos.
        def search(query):
            with YoutubeDL({
                "quiet": True, "no_warnings": True, "skip_download": True,
                "extract_flat": True, "ignoreerrors": True,
                "socket_timeout": 12, "retries": 1,
                "playlistend": 4, "noplaylist": True,
            }) as ydl:
                return ydl.extract_info("ytsearch4:" + query, download=False)
    found = {}
    errors, diagnostics = [], []
    for query in queries:
        count = 0
        try:
            data = search(query)
            entries = data.get("entries") or [] if isinstance(data, dict) else []
            for entry in entries:
                item = candidate(entry, query)
                if item and item["video_id"] not in found:
                    found[item["video_id"]] = item
                    count += 1
            status = "ok" if count or entries else "no_search_results"
        except Exception as exc:
            errors.append({"query": query, "status": "search_failed", "error_type": type(exc).__name__})
            status = "search_failed"
        diagnostics.append({"query": query, "new_candidates": count, "status": status})
    return {
        "candidates": list(found.values()),
        "errors": errors,
        "search_diagnostics": diagnostics,
        "status": "candidates_pending_review" if found else "no_candidates_found",
        "publication_allowed": False,
    }


if __name__ == "__main__":
    result = discover()
    Path("output").mkdir(parents=True, exist_ok=True)
    Path("output/clip-candidates.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Candidates:", len(result["candidates"]), "Errors:", len(result["errors"]))
    for row in result["search_diagnostics"]:
        print(row["new_candidates"], row["status"], "-", row["query"])
    # Zero matches is a meaningful failure, not a successful discovery.
    if not result["candidates"]:
        raise SystemExit("No YouTube video candidates found; inspect search diagnostics in artifact")
