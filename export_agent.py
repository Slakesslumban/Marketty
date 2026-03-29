"""
Export Agent — generates a PDF report from retrieved insights.
Runs RAG retrieval on the query, then exports the result as a PDF.
"""

import logging
from retrieval.hybrid_retriever import HybridRetriever
from agents.rag_agent import run_rag_agent
from export.pdf_generator import generate_report_pdf

logger = logging.getLogger(__name__)


def run_export_agent(query: str, retriever: HybridRetriever) -> dict:
    """
    Run the Export Agent:
    1. Extract a meaningful topic from the export request.
    2. Run RAG to get document insights.
    3. Generate a PDF report locally.

    Returns:
        {
            "answer": str,        # confirmation message
            "file_path": str,     # absolute path to PDF
            "query": str,
        }
    """
    topic = _extract_topic(query)
    logger.info(f"Export Agent: generating report for topic: {topic}")

    rag_result = run_rag_agent(topic, retriever)

    file_path = generate_report_pdf(
        query=topic,
        answer=rag_result["answer"],
        sources=rag_result["sources"],
        extra_sections={"Original Request": query},
    )

    answer = (
        f"Your report has been generated and saved locally.\n\n"
        f"File: {file_path}\n\n"
        f"Report covers: {topic}"
    )

    return {
        "answer": answer,
        "file_path": file_path,
        "query": query,
    }


def _extract_topic(query: str) -> str:
    """Strip export-related phrasing to get the core topic."""
    import re
    remove_phrases = [
        r"export\s+(a\s+)?(report|pdf|document)\s+(on|about|for|regarding)\s*",
        r"generate\s+(a\s+)?(report|pdf)\s+(on|about|for|regarding)\s*",
        r"create\s+(a\s+)?(report|pdf)\s+(on|about|for|regarding)\s*",
        r"make\s+(a\s+)?(report|pdf)\s+(on|about|for|regarding)\s*",
        r"(export|generate|create|make)\s+(a\s+)?pdf\s*",
        r"(export|generate|create|make)\s+(a\s+)?report\s*",
        r"(save|download)\s+(the\s+)?report\s*",
    ]
    result = query
    for pattern in remove_phrases:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE).strip()
    return result or query
