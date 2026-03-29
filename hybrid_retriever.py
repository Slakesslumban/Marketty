"""
Hybrid Retriever: merges FAISS (vector) + BM25 (keyword) results.
Normalizes scores from both systems and ranks by combined score.
"""

import logging
from typing import List

from retrieval.vector_store import VectorStore
from retrieval.bm25_store import BM25Store
from config import TOP_K_VECTOR, TOP_K_BM25, TOP_K_FINAL

logger = logging.getLogger(__name__)


class HybridRetriever:
    def __init__(self, vector_store: VectorStore, bm25_store: BM25Store):
        self.vector_store = vector_store
        self.bm25_store = bm25_store

    def retrieve(self, query: str, top_k: int = TOP_K_FINAL) -> List[dict]:
        """
        Retrieve top-k chunks using hybrid scoring.
        Combines normalized FAISS + BM25 scores (50/50 weight).
        Returns list of chunk dicts with merged scores.
        """
        vector_results = self.vector_store.search(query, top_k=TOP_K_VECTOR)
        bm25_results = self.bm25_store.search(query, top_k=TOP_K_BM25)

        scores: dict[int, dict] = {}

        if vector_results:
            max_v = max(s for _, s in vector_results) or 1e-9
            for chunk, score in vector_results:
                cid = chunk["chunk_id"]
                scores.setdefault(cid, {"chunk": chunk, "vector": 0.0, "bm25": 0.0})
                scores[cid]["vector"] = score / max_v

        if bm25_results:
            max_b = max(s for _, s in bm25_results) or 1e-9
            for chunk, score in bm25_results:
                cid = chunk["chunk_id"]
                scores.setdefault(cid, {"chunk": chunk, "vector": 0.0, "bm25": 0.0})
                scores[cid]["bm25"] = score / max_b

        ranked = sorted(
            scores.values(),
            key=lambda x: 0.5 * x["vector"] + 0.5 * x["bm25"],
            reverse=True,
        )

        results = []
        for item in ranked[:top_k]:
            chunk = dict(item["chunk"])
            chunk["hybrid_score"] = round(0.5 * item["vector"] + 0.5 * item["bm25"], 4)
            results.append(chunk)

        logger.debug(f"Hybrid retrieval returned {len(results)} chunks for query: {query[:80]}")
        return results


def build_retriever_from_pdf(pdf_path: str) -> HybridRetriever:
    """
    Convenience: load PDF, build both indexes, return a ready retriever.
    Use this once when setting up the system.
    """
    from retrieval.document_loader import load_and_chunk_pdf

    chunks = load_and_chunk_pdf(pdf_path)

    vector_store = VectorStore()
    vector_store.build(chunks)

    bm25_store = BM25Store()
    bm25_store.build(chunks)

    return HybridRetriever(vector_store, bm25_store)


def load_retriever() -> HybridRetriever:
    """
    Load existing indexes from disk.
    Raises RuntimeError if indexes haven't been built yet.
    """
    vector_store = VectorStore()
    bm25_store = BM25Store()

    v_ok = vector_store.load()
    b_ok = bm25_store.load()

    if not v_ok or not b_ok:
        raise RuntimeError(
            "Indexes not found. Run: python ingest.py --pdf path/to/your.pdf"
        )

    return HybridRetriever(vector_store, bm25_store)
