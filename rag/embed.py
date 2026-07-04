"""
Load chunks.jsonl, embed each chunk with sentence-transformers,
save embeddings + metadata to data/processed/embeddings.npz and
a corresponding chunks index (list aligned to embedding rows).
"""

import json
import numpy as np
from pathlib import Path

from sentence_transformers import SentenceTransformer

PROCESSED_DIR = Path(__file__).parent.parent / "data" / "processed"
CHUNKS_PATH = PROCESSED_DIR / "chunks.jsonl"
EMBEDDINGS_PATH = PROCESSED_DIR / "embeddings.npz"
CHUNKS_INDEX_PATH = PROCESSED_DIR / "chunks_index.json"
EMBED_MODEL = "all-MiniLM-L6-v2"


def load_chunks(path: Path) -> list[dict]:
    chunks = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    return chunks


def build_embeddings():
    chunks = load_chunks(CHUNKS_PATH)
    if not chunks:
        print(f"No chunks found at {CHUNKS_PATH}. Run prepare_corpus.py first.")
        return

    print(f"Loaded {len(chunks)} chunks.")

    model = SentenceTransformer(EMBED_MODEL)
    texts = [c["text"] for c in chunks]

    print("Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)

    # Save embeddings
    np.savez(EMBEDDINGS_PATH, embeddings=embeddings)
    print(f"Saved embeddings ({embeddings.shape}) to {EMBEDDINGS_PATH}")

    # Save chunks index (aligned to embedding rows)
    index_data = []
    for c in chunks:
        index_data.append({
            "id": c["id"],
            "section": c["section"],
            "source_file": c["source_file"],
            "text": c["text"],
        })
    with open(CHUNKS_INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index_data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(index_data)} chunks index to {CHUNKS_INDEX_PATH}")


if __name__ == "__main__":
    build_embeddings()
