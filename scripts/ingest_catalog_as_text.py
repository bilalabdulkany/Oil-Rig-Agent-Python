"""Convert the SEG catalog JSON into text and upload/index it via the backend."""
import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "datasets" / "seg_open_data_catalog.json"
TEXT = ROOT / "datasets" / "seg_open_data_catalog.txt"
API = "http://localhost:8000/api/upload"

items = json.loads(CATALOG.read_text(encoding="utf-8"))
TEXT.write_text("\n\n".join(f"{x['name']}\n{x['url']}\n{x.get('notes','')}" for x in items), encoding="utf-8")
with TEXT.open("rb") as f:
    r = requests.post(API, files={"file": (TEXT.name, f, "text/plain")}, timeout=60)
print(r.status_code, r.text)
