from pathlib import Path
from pypdf import PdfReader
import pandas as pd


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix in [".txt", ".md", ".log"]:
        return path.read_text(errors="ignore")
    if suffix in [".csv"]:
        df = pd.read_csv(path)
        return df.head(500).to_csv(index=False)
    raise ValueError(f"Unsupported file type: {suffix}")
