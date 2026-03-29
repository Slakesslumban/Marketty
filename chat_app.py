import streamlit as st
import sys
import os
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

st.set_page_config(
    page_title="Local Insights Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .intent-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .badge-document { background: #dbeafe; color: #1e40af; }
    .badge-live     { background: #dcfce7; color: #166534; }
    .badge-export   { background: #fef9c3; color: #854d0e; }
    .source-card {
        background: #f8fafc;
        border-left: 3px solid #2E75B6;
        padding: 6px 10px;
        margin: 4px 0;
        border-radius: 0 6px 6px 0;
        font-size: 12px;
        color: #374151;
    }
    .stChatMessage { border-radius: 12px; }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Loading AI system — this may take a minute on first run...")
def load_system():
    try:
        from retrieval.hybrid_retriever import load_retriever
        from graph import build_graph
        retriever = load_retriever()
        graph = build_graph(retriever)
        return graph, retriever, None
    except RuntimeError as e:
        return None, None, str(e)
    except Exception as e:
        return None, None, f"Unexpected error: {e}"


def intent_badge(intent: str) -> str:
    labels = {
        "document_query": ("Document", "badge-document"),
        "live_query":     ("Live Data", "badge-live"),
        "export_request": ("Export",   "badge-export"),
    }
    label, cls = labels.get(intent, ("Unknown", "badge-document"))
    return f'<span class="intent-badge {cls}">{label}</span>'


with st.sidebar:
    st.image("https://img.icons8.com/color/96/bot.png", width=60)
    st.title("Insights Bot")
    st.caption("Fully local · No cloud · No API keys")
    st.divider()

    st.markdown("**How to use:**")
    st.markdown("""
- 📄 Ask about your **document**
  > *"What are the key findings?"*
- 🌐 Get **live news** on any topic
  > *"Latest news on AI"*
- 📊 **Export a PDF report**
  > *"Export a report on main insights"*
""")
    st.divider()

    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Running locally on your machine")
    st.caption(f"Session started: {datetime.now().strftime('%H:%M')}")


st.title("💬 Local Insights Bot")
st.caption("Powered by LangGraph · HuggingFace · FAISS + BM25")

graph, retriever, load_error = load_system()

if load_error:
    if "Indexes not found" in load_error or "not found" in load_error.lower():
        st.error("📂 No document indexed yet.", icon="⚠️")
        st.info(
            "Run this command first, then restart the app:\n\n"
            "```bash\npython ingest.py --pdf path/to/your_document.pdf\n```"
        )
    else:
        st.error(f"Failed to load system: {load_error}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown(
            "Hello! I'm your **Local Insights Bot**. I can:\n\n"
            "- Answer questions about your document 📄\n"
            "- Fetch the latest news and trends 🌐\n"
            "- Generate and export PDF reports 📊\n\n"
            "What would you like to know?"
        )

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and msg.get("intent"):
            st.markdown(intent_badge(msg["intent"]), unsafe_allow_html=True)
        st.markdown(msg["content"])

        if msg.get("sources"):
            with st.expander(f"📚 Sources ({len(msg['sources'])})"):
                for s in msg["sources"]:
                    st.markdown(
                        f'<div class="source-card">'
                        f'<b>{s.get("source", "Document")}</b> — Page {s.get("page", "?")} '
                        f'&nbsp;|&nbsp; Score: {s.get("score", 0):.3f}'
                        f'<br><span style="color:#6b7280">{s.get("preview", "")[:150]}...</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        if msg.get("file_path") and Path(msg["file_path"]).exists():
            with open(msg["file_path"], "rb") as f:
                st.download_button(
                    label="⬇️ Download PDF Report",
                    data=f,
                    file_name=Path(msg["file_path"]).name,
                    mime="application/pdf",
                    key=f"dl_{msg['file_path']}",
                )

query = st.chat_input("Ask me anything about your document, or request live news...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                from graph import run_query
                result = run_query(query, retriever)

                intent  = result.get("intent", "document_query")
                answer  = result.get("answer", "No answer generated.")
                sources = result.get("sources") or []
                file_path = result.get("file_path")

                st.markdown(intent_badge(intent), unsafe_allow_html=True)
                st.markdown(answer)

                if sources:
                    with st.expander(f"📚 Sources ({len(sources)})"):
                        for s in sources:
                            st.markdown(
                                f'<div class="source-card">'
                                f'<b>{s.get("source", "Document")}</b> — Page {s.get("page", "?")} '
                                f'&nbsp;|&nbsp; Score: {s.get("score", 0):.3f}'
                                f'<br><span style="color:#6b7280">{s.get("preview", "")[:150]}...</span>'
                                f'</div>',
                                unsafe_allow_html=True,
                            )

                if file_path and Path(file_path).exists():
                    with open(file_path, "rb") as f:
                        st.download_button(
                            label="⬇️ Download PDF Report",
                            data=f,
                            file_name=Path(file_path).name,
                            mime="application/pdf",
                            key=f"dl_new_{file_path}",
                        )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "intent": intent,
                    "sources": sources,
                    "file_path": file_path,
                })

            except Exception as e:
                err = f"Error: {str(e)}"
                st.error(err)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": err,
                })
