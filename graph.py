"""
LangGraph Multi-Agent Orchestration.

Flow:
  START → router_node
    ├── "document_query" → rag_node → END
    ├── "live_query"     → live_node → END
    └── "export_request" → export_node → END

State travels through the graph as a typed dict.
"""

import logging
from typing import TypedDict, Optional, Annotated

from langgraph.graph import StateGraph, END, START

from agents.router import classify_intent
from agents.rag_agent import run_rag_agent
from agents.live_agent import run_live_agent
from agents.export_agent import run_export_agent
from retrieval.hybrid_retriever import HybridRetriever

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    query: str
    intent: Optional[str]
    answer: Optional[str]
    sources: Optional[list]
    items: Optional[list]
    file_path: Optional[str]
    error: Optional[str]


def build_graph(retriever: HybridRetriever) -> StateGraph:
    """Build and compile the LangGraph state machine."""

    def router_node(state: AgentState) -> AgentState:
        try:
            intent = classify_intent(state["query"])
            logger.info(f"Routed to: {intent}")
            return {**state, "intent": intent}
        except Exception as e:
            logger.error(f"Router error: {e}")
            return {**state, "intent": "document_query", "error": str(e)}

    def rag_node(state: AgentState) -> AgentState:
        try:
            result = run_rag_agent(state["query"], retriever)
            return {
                **state,
                "answer": result["answer"],
                "sources": result["sources"],
            }
        except Exception as e:
            logger.error(f"RAG Agent error: {e}")
            return {**state, "answer": f"Error retrieving document: {e}", "error": str(e)}

    def live_node(state: AgentState) -> AgentState:
        try:
            result = run_live_agent(state["query"])
            return {
                **state,
                "answer": result["answer"],
                "items": result["items"],
            }
        except Exception as e:
            logger.error(f"Live Agent error: {e}")
            return {**state, "answer": f"Error fetching live data: {e}", "error": str(e)}

    def export_node(state: AgentState) -> AgentState:
        try:
            result = run_export_agent(state["query"], retriever)
            return {
                **state,
                "answer": result["answer"],
                "file_path": result["file_path"],
            }
        except Exception as e:
            logger.error(f"Export Agent error: {e}")
            return {**state, "answer": f"Error generating export: {e}", "error": str(e)}

    def route_by_intent(state: AgentState) -> str:
        intent = state.get("intent", "document_query")
        return intent

    builder = StateGraph(AgentState)

    builder.add_node("router", router_node)
    builder.add_node("rag", rag_node)
    builder.add_node("live", live_node)
    builder.add_node("export", export_node)

    builder.add_edge(START, "router")
    builder.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "document_query": "rag",
            "live_query": "live",
            "export_request": "export",
        },
    )
    builder.add_edge("rag", END)
    builder.add_edge("live", END)
    builder.add_edge("export", END)

    return builder.compile()


def run_query(query: str, retriever: HybridRetriever) -> AgentState:
    """Run a single query through the full agent graph."""
    graph = build_graph(retriever)
    initial_state: AgentState = {
        "query": query,
        "intent": None,
        "answer": None,
        "sources": None,
        "items": None,
        "file_path": None,
        "error": None,
    }
    result = graph.invoke(initial_state)
    return result
