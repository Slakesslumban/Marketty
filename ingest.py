"""
Document Ingestion Script.
Run this ONCE to process your PDF and build the search indexes.

Usage:
    python ingest.py --pdf path/to/your_document.pdf

The indexes are saved to data/index/ and reused automatically.
Re-run this if you update your PDF.
"""

import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Ingest a PDF into the hybrid search index.")
    parser.add_argument("--pdf", required=True, help="Path to the PDF file to ingest")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        logger.error(f"PDF not found: {pdf_path}")
        sys.exit(1)

    logger.info("=" * 60)
    logger.info("Local Multi-Agent System — Document Ingestion")
    logger.info("=" * 60)
    logger.info(f"PDF: {pdf_path.name}")

    from retrieval.document_loader import load_and_chunk_pdf
    from retrieval.vector_store import VectorStore
    from retrieval.bm25_store import BM25Store

    logger.info("\nStep 1: Loading and chunking PDF...")
    chunks = load_and_chunk_pdf(pdf_path)
    logger.info(f"  → {len(chunks)} chunks created")

    logger.info("\nStep 2: Building FAISS vector index...")
    logger.info("  (Downloading embedding model on first run — ~90 MB for all-MiniLM-L6-v2)")
    vector_store = VectorStore()
    vector_store.build(chunks)
    logger.info("  → FAISS index built")

    logger.info("\nStep 3: Building BM25 keyword index...")
    bm25_store = BM25Store()
    bm25_store.build(chunks)
    logger.info("  → BM25 index built")

    logger.info("\n" + "=" * 60)
    logger.info("Ingestion complete!")
    logger.info("You can now run:")
    logger.info("  python main.py                 (interactive CLI)")
    logger.info("  python bot_server.py           (Teams bot)")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
