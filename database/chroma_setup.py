"""
chroma_setup.py
Sets up a local persistent ChromaDB collection for candidate profiles.
Loads data/sample_candidates.json, embeds each resume_text using
SentenceTransformer('all-MiniLM-L6-v2'), and upserts into the collection.
"""

import json
import os
import chromadb
from typing import Optional
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# ── Paths ──────────────────────────────────────────────────────────────────────
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CHROMA_DIR = os.path.join(_BASE_DIR, "chroma_db")
_DATA_PATH = os.path.join(_BASE_DIR, "data", "sample_candidates.json")

# ── Singletons (module-level so they are reused across imports) ────────────────
_client: Optional[chromadb.PersistentClient] = None
_collection = None
_embedder: Optional[SentenceTransformer] = None


def _get_embedder() -> SentenceTransformer:  # type: ignore[return]
    """Lazy-load the SentenceTransformer model once."""
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def _get_client() -> chromadb.PersistentClient:  # type: ignore[return]
    """Lazy-load the ChromaDB persistent client once."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=_CHROMA_DIR)
    return _client


def get_collection():
    """
    Returns the 'candidates' ChromaDB collection.
    Creates and populates it on first call (idempotent – uses upsert).
    """
    global _collection
    if _collection is not None:
        return _collection

    client = _get_client()

    # Create (or get existing) collection with cosine distance metric
    _collection = client.get_or_create_collection(
        name="candidates",
        metadata={"hnsw:space": "cosine"},
    )

    # If collection is already populated, skip loading
    if _collection.count() > 0:
        return _collection

    # ── Load candidate data ────────────────────────────────────────────────────
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        candidates: list[dict] = json.load(f)

    embedder = _get_embedder()

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for candidate in candidates:
        resume_text: str = candidate["resume_text"]
        ids.append(candidate["id"])
        embeddings.append(embedder.encode(resume_text).tolist())
        documents.append(resume_text)
        metadatas.append(
            {
                "id": candidate["id"],
                "name": candidate["name"],
                "email": candidate["email"],
                "skills": candidate["skills"],
                "experience_years": int(candidate["experience_years"]),
            }
        )

    # Upsert so re-running is safe
    _collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )

    return _collection


# ── CLI test ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    col = get_collection()
    print(f"Loaded {col.count()} candidates into ChromaDB")
