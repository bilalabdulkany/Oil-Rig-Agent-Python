import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
from app.core.config import settings
from app.utils.text_splitter import chunk_text

DOCS_PATH = settings.data_dir / "index" / "docs.jsonl"
VECTORIZER_PATH = settings.data_dir / "index" / "tfidf.pkl"
MATRIX_PATH = settings.data_dir / "index" / "matrix.pkl"

class VectorService:
    def __init__(self):
        self.docs: list[dict] = []
        self.vectorizer = None
        self.matrix = None
        self.load()

    def load(self):
        if DOCS_PATH.exists():
            self.docs = [json.loads(line) for line in DOCS_PATH.read_text().splitlines() if line.strip()]
        if VECTORIZER_PATH.exists() and MATRIX_PATH.exists():
            self.vectorizer = pickle.loads(VECTORIZER_PATH.read_bytes())
            self.matrix = pickle.loads(MATRIX_PATH.read_bytes())

    def rebuild(self):
        texts = [d["text"] for d in self.docs]
        if not texts:
            self.vectorizer = None
            self.matrix = None
            return
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=20000)
        self.matrix = self.vectorizer.fit_transform(texts)
        VECTORIZER_PATH.write_bytes(pickle.dumps(self.vectorizer))
        MATRIX_PATH.write_bytes(pickle.dumps(self.matrix))

    def add_document(self, source_name: str, text: str, metadata: dict | None = None) -> int:
        metadata = metadata or {}
        chunks = chunk_text(text)
        start_count = len(self.docs)
        for i, chunk in enumerate(chunks):
            self.docs.append({
                "id": f"{source_name}::chunk-{i}",
                "source": source_name,
                "chunk": i,
                "text": chunk,
                "metadata": metadata,
            })
        DOCS_PATH.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in self.docs))
        self.rebuild()
        return len(self.docs) - start_count

    def search(self, query: str, k: int = 5) -> list[dict]:
        if not self.docs or self.vectorizer is None or self.matrix is None:
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).flatten()
        ranked = scores.argsort()[::-1][:k]
        results = []
        for idx in ranked:
            doc = dict(self.docs[int(idx)])
            doc["score"] = float(scores[int(idx)])
            results.append(doc)
        return results

vector_service = VectorService()
