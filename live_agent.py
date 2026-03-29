"""
Live Data Agent — fetches real-time information without any API keys.
Sources:
  - Reddit JSON API (public, no auth required)
  - Google News RSS (public XML feed)
  - BBC News RSS (fallback)
"""

import logging
import re
from typing import Optional
from datetime import datetime

import requests
import feedparser

from llm.local_llm import generate_text

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; LocalAgent/1.0; research purposes)"
}
TIMEOUT = 10


def _fetch_reddit(query: str, limit: int = 5) -> list[dict]:
    """Fetch Reddit posts via the public JSON API."""
    try:
        search_q = query.replace(" ", "+")
        url = f"https://www.reddit.com/search.json?q={search_q}&sort=new&limit={limit}"
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        items = []
        for post in data.get("data", {}).get("children", []):
            p = post.get("data", {})
            items.append({
                "title": p.get("title", ""),
                "summary": p.get("selftext", "")[:300] or p.get("url", ""),
                "url": f"https://reddit.com{p.get('permalink', '')}",
                "source": f"r/{p.get('subreddit', 'reddit')}",
                "published": datetime.utcfromtimestamp(
                    p.get("created_utc", 0)
                ).strftime("%Y-%m-%d %H:%M UTC"),
            })
        return items
    except Exception as e:
        logger.warning(f"Reddit fetch failed: {e}")
        return []


def _fetch_rss(feed_url: str, source_name: str, limit: int = 5) -> list[dict]:
    """Fetch items from any RSS/Atom feed."""
    try:
        feed = feedparser.parse(feed_url)
        items = []
        for entry in feed.entries[:limit]:
            summary = re.sub(r"<[^>]+>", "", entry.get("summary", ""))[:300]
            items.append({
                "title": entry.get("title", ""),
                "summary": summary,
                "url": entry.get("link", ""),
                "source": source_name,
                "published": entry.get("published", ""),
            })
        return items
    except Exception as e:
        logger.warning(f"RSS fetch failed ({source_name}): {e}")
        return []


def fetch_live_data(query: str) -> list[dict]:
    """Fetch live data from multiple sources and merge."""
    topic = query.replace('"', "")
    gnews_url = f"https://news.google.com/rss/search?q={topic.replace(' ', '+')}&hl=en-US&gl=US&ceid=US:en"
    bbc_url = "https://feeds.bbci.co.uk/news/world/rss.xml"

    results = []
    results.extend(_fetch_reddit(query, limit=3))
    results.extend(_fetch_rss(gnews_url, "Google News", limit=4))
    results.extend(_fetch_rss(bbc_url, "BBC News", limit=3))

    return results[:10]


def _format_items(items: list[dict]) -> str:
    parts = []
    for i, item in enumerate(items, 1):
        parts.append(
            f"{i}. [{item['source']}] {item['title']}\n"
            f"   {item['summary']}\n"
            f"   Published: {item.get('published', 'N/A')}\n"
            f"   URL: {item.get('url', '')}"
        )
    return "\n\n".join(parts)


def run_live_agent(query: str) -> dict:
    """
    Run live data agent: fetch + summarize with local LLM.

    Returns:
        {
            "answer": str,
            "items": list[dict],
            "query": str,
        }
    """
    logger.info(f"Live Agent: fetching data for: {query[:80]}")
    items = fetch_live_data(query)

    if not items:
        return {
            "answer": "I couldn't fetch live data right now. Please check your internet connection.",
            "items": [],
            "query": query,
        }

    context = _format_items(items)
    system_prompt = (
        "You are a helpful assistant summarizing recent news and online discussions. "
        "Summarize the key points from the provided items in response to the user's question. "
        "Be concise, factual, and mention the sources."
    )

    prompt = f"Recent items about '{query}':\n\n{context}\n\nQuestion: {query}\n\nSummary:"
    answer = generate_text(prompt, system_prompt=system_prompt)

    return {
        "answer": answer,
        "items": items,
        "query": query,
    }
