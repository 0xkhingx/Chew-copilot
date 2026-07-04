"""
Read PDFs from data/raw/, extract text, chunk into ~300-400 token passages,
preserve section headers as metadata, save as data/processed/chunks.jsonl.
"""

import json
import re
import os
from pathlib import Path

RAW_DIR = Path(__file__).parent / "raw"
PROCESSED_DIR = Path(__file__).parent / "processed"
CHUNKS_PATH = PROCESSED_DIR / "chunks.jsonl"


def extract_text_from_pdf(path: Path) -> list[dict]:
    """Extract text from a PDF, returning list of {heading, text} blocks."""
    try:
        import pypdf
    except ImportError:
        raise ImportError("Install pypdf: pip install pypdf")

    reader = pypdf.PdfReader(path)
    blocks = []
    current_heading = None
    current_text = []

    for page in reader.pages:
        text = page.extract_text()
        if not text:
            continue
        lines = text.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Heuristic: short uppercase/bold-like lines are headings
            if (
                len(line) < 100
                and (line.isupper() or line[0].isupper())
                and not line.endswith(".")
            ):
                if current_heading and current_text:
                    blocks.append({"heading": current_heading, "text": "\n".join(current_text).strip()})
                current_heading = line[:80]
                current_text = []
            else:
                current_text.append(line)

    if current_heading and current_text:
        blocks.append({"heading": current_heading, "text": "\n".join(current_text).strip()})

    return blocks


def chunk_text(block: dict, max_tokens: int = 350) -> list[str]:
    """Split block text into chunks of roughly max_tokens words."""
    text = block["text"]
    words = text.split()
    chunks = []
    for i in range(0, len(words), max_tokens):
        chunk = " ".join(words[i : i + max_tokens])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


def build_chunks() -> list[dict]:
    chunks = []
    chunk_id = 0

    pdf_files = sorted(RAW_DIR.glob("*.pdf")) + sorted(RAW_DIR.glob("*.PDF"))
    if pdf_files:
        print(f"Found {len(pdf_files)} PDF(s) in {RAW_DIR}")
        for pdf_path in pdf_files:
            print(f"  Processing: {pdf_path.name}")
            blocks = extract_text_from_pdf(pdf_path)
            source = pdf_path.stem
            for block in blocks:
                section = block["heading"] or source
                text_chunks = chunk_text(block)
                for text in text_chunks:
                    chunks.append({
                        "id": f"chunk-{chunk_id:04d}",
                        "text": text,
                        "section": section,
                        "source_file": source,
                    })
                    chunk_id += 1
    else:
        print("No PDFs found in data/raw/. No chunks generated.")

    print(f"Total chunks: {len(chunks)}")
    return chunks


def save_chunks(chunks: list[dict]):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    print(f"Saved {len(chunks)} chunks to {CHUNKS_PATH}")


if __name__ == "__main__":
    chunks = build_chunks()
    save_chunks(chunks)
