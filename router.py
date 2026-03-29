"""
Router Agent — classifies user intent into one of:
  - "document_query"  → route to RAG agent
  - "live_query"      → route to Live Data agent
  - "export_request"  → route to Export agent
Uses keyword rules first (fast, zero-cost), then LLM fallback.
"""

import re
import logging
from typing import Literal

from llm.local_llm import generate_text

logger = logging.getLogger(__name__)

Intent = Literal["document_query", "live_query", "export_request"]

EXPORT_KEYWORDS = [
    "export", "generate report", "create pdf", "make pdf",
    "save report", "download", "pdf report", "write report",
]

LIVE_KEYWORDS = [
    "latest", "recent", "today", "news", "trending", "current",
    "what's happening", "reddit", "live", "now", "update",
]


def classify_intent(query: str) -> Intent:
    """
    Classify the user query into an intent.
    Tries fast keyword matching first; falls back to LLM.
    """
    q_lower = query.lower()

    if any(kw in q_lower for kw in EXPORT_KEYWORDS):
        logger.info(f"Router → export_request (keyword match)")
        return "export_request"

    if any(kw in q_lower for kw in LIVE_KEYWORDS):
        logger.info(f"Router → live_query (keyword match)")
        return "live_query"

    return _llm_classify(query)


def _llm_classify(query: str) -> Intent:
    """Use LLM to classify intent when keyword matching is uncertain."""
    system_prompt = (
        "You are a query classifier. Classify the user query into exactly one of these intents:\n"
        "- document_query: question about a document, PDF, report, or stored knowledge\n"
        "- live_query: question about current events, news, or real-time information\n"
        "- export_request: request to generate, export, or save a report or PDF\n\n"
        "Respond with ONLY the intent label, nothing else."
    )

    result = generate_text(query, system_prompt=system_prompt).strip().lower()

    for intent in ("document_query", "live_query", "export_request"):
        if intent in result:
            logger.info(f"Router → {intent} (LLM classification)")
            return intent

    logger.info("Router → document_query (fallback)")
    return "document_query"
