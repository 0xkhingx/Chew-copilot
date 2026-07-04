"""
Embed a query string, do cosine similarity search against embeddings.npz,
return top-k chunks with section metadata.
"""

import json
import numpy as np
from pathlib import Path

from sentence_transformers import SentenceTransformer

PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
EMBEDDINGS_PATH = PROCESSED_DIR / "embeddings.npz"
CHUNKS_INDEX_PATH = PROCESSED_DIR / "chunks_index.json"
EMBED_MODEL = "all-MiniLM-L6-v2"

_model = None
_embeddings = None
_chunks_index = None


def _load():
    global _model, _embeddings, _chunks_index
    if _chunks_index is None:
        _model = SentenceTransformer(EMBED_MODEL)
        with np.load(EMBEDDINGS_PATH) as data:
            _embeddings = data["embeddings"]
        with open(CHUNKS_INDEX_PATH, encoding="utf-8") as f:
            _chunks_index = json.load(f)


def retrieve(query: str, k: int = 4) -> list[dict]:
    _load()
    query_vec = _model.encode([query])
    # Cosine similarity
    scores = np.dot(_embeddings, query_vec.T).flatten()
    top_indices = np.argsort(scores)[-k:][::-1]

    results = []
    for idx in top_indices:
        chunk = _chunks_index[idx]
        results.append({
            "id": chunk["id"],
            "text": chunk["text"],
            "section": chunk["section"],
            "source": chunk["source_file"],
            "score": float(scores[idx]),
        })
    return results
