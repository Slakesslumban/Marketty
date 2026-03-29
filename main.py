"""
Interactive CLI for the Local Multi-Agent System.
Run this after ingesting your PDF with ingest.py.

Usage:
    python main.py

Commands inside the CLI:
    <any question>          → asks the agent
    quit / exit / q         → exit
    help                    → show help
"""

import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)

HELP_TEXT = """
Local Multi-Agent System — Help
================================
Document queries:
  "What does the report say about X?"
  "Summarize the key findings"
  "What are the recommendations?"

Live data queries:
  "Latest news about artificial intelligence"
  "Recent Reddit discussions on machine learning"

Export requests:
  "Export a report on AI trends"
  "Generate a PDF about the main findings"

Type 'quit' or 'exit' to leave.
"""


def main():
    print("\n" + "=" * 60)
    print("  Local Multi-Agent System (LangGraph + HuggingFace)")
    print("  Fully local | No cloud | No API keys")
    print("=" * 60)
    print("Loading indexes and LLM (first run downloads the model)...")

    try:
        from retrieval.hybrid_retriever import load_retriever
        retriever = load_retriever()
    except RuntimeError as e:
        print(f"\nERROR: {e}")
        print("\nPlease run first:  python ingest.py --pdf path/to/your.pdf")
        sys.exit(1)

    from graph import run_query

    print("\nSystem ready! Type 'help' for usage examples.\n")

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not query:
            continue

        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if query.lower() == "help":
            print(HELP_TEXT)
            continue

        print("\nAgent: thinking...\n")

        try:
            result = run_query(query, retriever)

            print(f"[Intent: {result.get('intent', 'unknown')}]")
            print("-" * 50)
            print(result.get("answer", "No answer generated."))

            if result.get("file_path"):
                print(f"\n📄 Report saved: {result['file_path']}")

            if result.get("sources"):
                print("\nSources:")
                for s in result["sources"][:3]:
                    print(f"  • {s.get('source', '')} — Page {s.get('page', '?')} (score: {s.get('score', 0):.3f})")

            if result.get("error"):
                print(f"\n⚠ Warning: {result['error']}")

        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
            print(f"Error: {e}")

        print()


if __name__ == "__main__":
    main()
