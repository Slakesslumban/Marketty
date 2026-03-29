"""
RAG Agent — answers document-based questions using hybrid retrieval + local LLM.
Retrieves relevant chunks from the ingested PDF and generates a grounded answer.
"""

import logging
from typing import Optional

from retrieval.hybrid_retriever import HybridRetriever
from llm.local_llm import generate_text
from config import TOP_K_FINAL

logger = logging.getLogger(__name__)


def _format_context(chunks: list[dict]) -> str:
    """Format retrieved chunks into a readable context block."""
    parts = []
    for i, chunk in enumerate(chunks, 1):
        source_info = f"[Source: {chunk.get('source', 'document')}, Page {chunk.get('page', '?')}]"
        parts.append(f"Excerpt {i} {source_info}:\n{chunk['text']}")
    return "\n\n---\n\n".join(parts)


def run_rag_agent(
    query: str,
    retriever: HybridRetriever,
    top_k: int = TOP_K_FINAL,
) -> dict:
    """
    Run RAG agent for a document query.

    Returns:
        {
            "answer": str,
            "sources": list[dict],  # chunk metadata
            "query": str,
        }
    """
    logger.info(f"RAG Agent: retrieving chunks for query: {query[:80]}")
    chunks = retriever.retrieve(query, top_k=top_k)

    if not chunks:
        return {
            "answer": "I couldn't find relevant information in the document for your question.",
            "sources": [],
            "query": query,
        }

    context = _format_context(chunks)

    system_prompt = (
        "You are a helpful assistant that answers questions based on provided document excerpts. "
        "Answer the question using ONLY the information in the excerpts below. "
        "If the answer is not in the excerpts, say 'I don't have that information in the document.' "
        "Be concise and accurate. Cite the source page numbers when relevant."
    )

    prompt = (
        f"Document excerpts:\n\n{context}\n\n"
        f"Question: {query}\n\n"
        "Answer:"
    )

    answer = generate_text(prompt, system_prompt=system_prompt)

    sources = [
        {
            "source": c.get("source", ""),
            "page": c.get("page", "?"),
            "score": c.get("hybrid_score", 0),
            "preview": c["text"][:200] + "..." if len(c["text"]) > 200 else c["text"],
        }
        for c in chunks
    ]

    return {
        "answer": answer,
        "sources": sources,
        "query": query,
    }
