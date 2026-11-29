"""Classify license metadata without granting permission automatically."""
def classify(item):
    license_text = str(item.get("license") or "").strip().casefold()
    cc = license_text in {"creative commons attribution license (reuse allowed)", "creative commons attribution", "cc by", "cc by 4.0"}
    return {
        "url": item.get("url"),
        "reported_license": item.get("license"),
        "license_status": "cc_candidate" if cc else "unknown_or_restricted",
        "rights_review_required": True,
        "reuse_permission": "pending",
        "publication_allowed": False,
    }
