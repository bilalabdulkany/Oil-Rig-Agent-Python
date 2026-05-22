"""
SEG Open Data helper.

The official catalog is at https://wiki.seg.org/wiki/Open_data . This script tries to read links
from that page locally on your machine. If the website blocks automated access, it writes a
starter catalog with well-known SEG/Open geoscience data entry points and mirrors.

Usage:
  python scripts/seg_open_data_helper.py
"""
from __future__ import annotations
import json
from pathlib import Path
import requests
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parents[1] / "datasets" / "seg_open_data_catalog.json"
SEG_URL = "https://wiki.seg.org/wiki/Open_data"

FALLBACK = [
    {
        "name": "SEG Wiki Open Data catalog",
        "url": SEG_URL,
        "notes": "Official catalog of open geophysical datasets. Open in browser if automated fetch is blocked.",
    },
    {
        "name": "SEAM Open Data",
        "url": "https://seg.org/seam/open-data/",
        "notes": "Selected SEAM data for research, education, and technology development.",
    },
    {
        "name": "Poseidon 3D Seismic on AWS Open Data Registry",
        "url": "https://registry.opendata.aws/tgs-opendata-poseidon/",
        "notes": "3D seismic data originally referenced through SEG Open Data Wiki; very large data, use for metadata/demo first.",
    },
    {
        "name": "Open Geoscience Repository list",
        "url": "https://github.com/yohanesnuwara/open-geoscience-repository",
        "notes": "Community curated list of SEG Wiki Open Data items accessible for Python workflows.",
    },
]

def fetch_seg_links() -> list[dict]:
    headers = {"User-Agent": "Mozilla/5.0 educational hackathon data catalog helper"}
    resp = requests.get(SEG_URL, headers=headers, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    items = []
    for a in soup.select("a[href]"):
        text = " ".join(a.get_text(" ").split())
        href = a["href"]
        if not text or len(text) < 4:
            continue
        if href.startswith("/"):
            href = "https://wiki.seg.org" + href
        if any(key in text.lower() for key in ["data", "seismic", "marmousi", "well", "poseidon", "seam", "model"]):
            items.append({"name": text, "url": href, "notes": "Parsed from SEG Open Data page."})
    # de-dupe
    seen = set()
    deduped = []
    for item in items:
        key = (item["name"], item["url"])
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped[:80]

if __name__ == "__main__":
    try:
        catalog = fetch_seg_links()
        if len(catalog) < 5:
            raise RuntimeError("Parsed too few links; using fallback catalog.")
    except Exception as exc:
        catalog = FALLBACK + [{"name": "Fetch note", "url": SEG_URL, "notes": f"Automated fetch failed: {exc}"}]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    print(f"Wrote {len(catalog)} catalog entries to {OUT}")
