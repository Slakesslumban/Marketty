"""
BM25 keyword-based retrieval using rank_bm25.
Complements FAISS by capturing exact keyword matches.
"""

import logging
import pickle
import re
from pathlib import Path
from typing import List, Tuple

from rank_bm25 import BM25Okapi

from config import INDEX_DIR, TOP_K_BM25

logger = logging.getLogger(__name__)

BM25_FILE = INDEX_DIR / "bm25.pkl"


def _tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer."""
    text = text.lower()
    tokens = re.findall(r"\b\w+\b", text)
    return tokens


class BM25Store:
    def __init__(self):
        self._bm25 = None
        self._chunks: List[dict] = []

    def build(self, chunks: List[dict]) -> None:
        """Build BM25 index from document chunks."""
        logger.info(f"Building BM25 index for {len(chunks)} chunks...")
        self._chunks = chunks
        tokenized = [_tokenize(c["text"]) for c in chunks]
        self._bm25 = BM25Okapi(tokenized)

        self._save()
        logger.info("BM25 index built and saved.")

    def _save(self) -> None:
        with open(BM25_FILE, "wb") as f:
            pickle.dump({"bm25": self._bm25, "chunks": self._chunks}, f)
        logger.info(f"BM25 index saved to {BM25_FILE}")

    def load(self) -> bool:
        """Load existing BM25 index from disk. Returns True if successful."""
        if not BM25_FILE.exists():
            return False
        with open(BM25_FILE, "rb") as f:
            data = pickle.load(f)
        self._bm25 = data["bm25"]
        self._chunks = data["chunks"]
        logger.info(f"Loaded BM25 index with {len(self._chunks)} chunks.")
        return True

    def search(self, query: str, top_k: int = TOP_K_BM25) -> List[Tuple[dict, float]]:
        """Return top-k chunks by BM25 score."""
        if self._bm25 is None:
            raise RuntimeError("BM25 index not built or loaded.")

        tokens = _tokenize(query)
        scores = self._bm25.get_scores(tokens)

        top_indices = scores.argsort()[::-1][:top_k]
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append((self._chunks[int(idx)], float(scores[idx])))
        return results

    @property
    def is_ready(self) -> bool:
        return self._bm25 is not None and len(self._chunks) > 0
