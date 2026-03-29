"""
FAISS vector store for semantic/dense retrieval.
Uses sentence-transformers embeddings — runs entirely locally.
"""

import logging
import pickle
from pathlib import Path
from typing import List, Tuple

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL_ID, INDEX_DIR, TOP_K_VECTOR

logger = logging.getLogger(__name__)

INDEX_FILE = INDEX_DIR / "faiss.index"
CHUNKS_FILE = INDEX_DIR / "chunks.pkl"


class VectorStore:
    def __init__(self):
        self._model = None
        self._index = None
        self._chunks: List[dict] = []

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info(f"Loading embedding model: {EMBEDDING_MODEL_ID}")
            self._model = SentenceTransformer(EMBEDDING_MODEL_ID)
        return self._model

    def build(self, chunks: List[dict]) -> None:
        """Build FAISS index from document chunks."""
        logger.info(f"Building FAISS index for {len(chunks)} chunks...")
        self._chunks = chunks
        texts = [c["text"] for c in chunks]

        embeddings = self.model.encode(texts, show_progress_bar=True, batch_size=32)
        embeddings = np.array(embeddings, dtype=np.float32)

        dim = embeddings.shape[1]
        self._index = faiss.IndexFlatIP(dim)
        faiss.normalize_L2(embeddings)
        self._index.add(embeddings)

        self._save()
        logger.info("FAISS index built and saved.")

    def _save(self) -> None:
        faiss.write_index(self._index, str(INDEX_FILE))
        with open(CHUNKS_FILE, "wb") as f:
            pickle.dump(self._chunks, f)
        logger.info(f"Index saved to {INDEX_DIR}")

    def load(self) -> bool:
        """Load existing index from disk. Returns True if successful."""
        if not INDEX_FILE.exists() or not CHUNKS_FILE.exists():
            return False
        self._index = faiss.read_index(str(INDEX_FILE))
        with open(CHUNKS_FILE, "rb") as f:
            self._chunks = pickle.load(f)
        logger.info(f"Loaded FAISS index with {len(self._chunks)} chunks.")
        return True

    def search(self, query: str, top_k: int = TOP_K_VECTOR) -> List[Tuple[dict, float]]:
        """Return top-k chunks most similar to query, with scores."""
        if self._index is None:
            raise RuntimeError("Index not built or loaded. Call build() or load() first.")

        query_emb = self.model.encode([query])
        query_emb = np.array(query_emb, dtype=np.float32)
        faiss.normalize_L2(query_emb)

        scores, indices = self._index.search(query_emb, top_k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                results.append((self._chunks[idx], float(score)))
        return results

    @property
    def is_ready(self) -> bool:
        return self._index is not None and len(self._chunks) > 0
