"""
PDF document loader and chunker.
Uses PyMuPDF (fitz) for robust PDF text extraction.
Place your PDF in the data/ folder.
"""

import logging
from pathlib import Path
from typing import List

import fitz  # PyMuPDF

from config import CHUNK_SIZE, CHUNK_OVERLAP

logger = logging.getLogger(__name__)


def load_pdf(pdf_path: str | Path) -> List[dict]:
    """
    Load a PDF and return a list of page-level text dicts.
    Each dict has: {"text": str, "page": int, "source": str}
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    logger.info(f"Loading PDF: {pdf_path.name}")
    pages = []

    with fitz.open(str(pdf_path)) as doc:
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({
                    "text": text,
                    "page": page_num,
                    "source": pdf_path.name,
                })

    logger.info(f"Loaded {len(pages)} pages from {pdf_path.name}")
    return pages


def chunk_pages(pages: List[dict]) -> List[dict]:
    """
    Split page texts into overlapping chunks of ~CHUNK_SIZE characters.
    Returns chunks with metadata: text, page, source, chunk_id.
    """
    chunks = []
    chunk_id = 0

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + CHUNK_SIZE
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page["page"],
                    "source": page["source"],
                    "chunk_id": chunk_id,
                })
                chunk_id += 1

            if end >= len(text):
                break
            start = end - CHUNK_OVERLAP

    logger.info(f"Split into {len(chunks)} chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    return chunks


def load_and_chunk_pdf(pdf_path: str | Path) -> List[dict]:
    """Convenience function: load PDF and return chunks."""
    pages = load_pdf(pdf_path)
    return chunk_pages(pages)
