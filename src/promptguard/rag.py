"""RAG: section-aware chunking, embeddings, FAISS index, top-k retrieval, citations [doc_id:section]."""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path

import faiss
import numpy as np

from promptguard import ROOT
from promptguard.text import content_words

SECTION = re.compile(r"^## (\d+)\.\s*(.+)$", re.M)


@dataclass
class Chunk:
    doc_id: str
    section: str
    title: str
    text: str

    @property
    def cite(self) -> str:
        return f"[{self.doc_id}:{self.section}]"


def chunk_document(doc_id: str, markdown: str, size: int = 400, overlap: int = 80) -> list[Chunk]:
    """Split by '## N. Heading' sections, then window each section by ``size`` chars with ``overlap``."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    chunks: list[Chunk] = []
    parts = SECTION.split(markdown)  # [preamble, num, title, body, num, title, body, ...]
    for i in range(1, len(parts), 3):
        num, title, body = parts[i], parts[i + 1].strip(), " ".join(parts[i + 2].split())
        start = 0
        while True:
            chunks.append(Chunk(doc_id, num, title, body[start : start + size]))
            if start + size >= len(body):
                break
            start += size - overlap
    return chunks


class HashingEmbedder:
    """Dependency-free deterministic embedding: hashed unigrams+bigrams of stemmed content words."""

    def __init__(self, dim: int = 1024) -> None:
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype="float32")
        for i, t in enumerate(texts):
            words = sorted(content_words(t))
            feats = words + [f"{a}_{b}" for a, b in zip(words, words[1:], strict=False)]
            for f in feats:
                h = int(hashlib.md5(f.encode()).hexdigest(), 16)
                out[i, h % self.dim] += 1.0 if not f.count("_") else 0.5
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.maximum(norms, 1e-9)


class OpenAIEmbedder:
    def __init__(self, model: str = "text-embedding-3-small") -> None:
        import openai

        self.client, self.model = openai.OpenAI(), model

    def embed(self, texts: list[str]) -> np.ndarray:
        r = self.client.embeddings.create(model=self.model, input=texts)
        v = np.array([d.embedding for d in r.data], dtype="float32")
        return v / np.linalg.norm(v, axis=1, keepdims=True)


def get_embedder() -> HashingEmbedder | OpenAIEmbedder:
    return OpenAIEmbedder() if os.getenv("PROMPTGUARD_EMBEDDINGS") == "openai" else HashingEmbedder()


class PolicyIndex:
    def __init__(self, chunks: list[Chunk], embedder: HashingEmbedder | OpenAIEmbedder | None = None) -> None:
        self.chunks = chunks
        self.embedder = embedder or get_embedder()
        vecs = self.embedder.embed([f"{c.title}. {c.text}" for c in chunks])
        self.index = faiss.IndexFlatIP(vecs.shape[1])  # cosine similarity on normalised vectors
        self.index.add(vecs)

    @classmethod
    def from_dir(cls, path: Path | None = None, size: int = 400, overlap: int = 80) -> PolicyIndex:
        path = path or ROOT / "data" / "policies"
        chunks = [c for f in sorted(path.glob("*.md")) for c in chunk_document(f.stem, f.read_text(), size, overlap)]
        return cls(chunks)

    def search(self, query: str, k: int = 4) -> list[tuple[Chunk, float]]:
        scores, idx = self.index.search(self.embedder.embed([query]), k)
        return [(self.chunks[i], float(s)) for i, s in zip(idx[0], scores[0], strict=True) if i >= 0]

    def section_text(self, doc_id: str, section: str) -> str:
        return " ".join(c.text for c in self.chunks if c.doc_id == doc_id and c.section == section)


def format_context(chunks: list[Chunk]) -> str:
    return "\n".join(f"{c.cite} {c.text}" for c in chunks)


CITATION = re.compile(r"\[([A-Z]{3}-\d{3})(?::(\d+))?\]")


def extract_citations(answer: str) -> list[tuple[str, str | None]]:
    return [(d, s or None) for d, s in CITATION.findall(answer)]
