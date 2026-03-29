# Local Multi-Agent AI System

A fully local, open-source multi-agent system using **LangGraph** + **HuggingFace Transformers**.
No API keys. No cloud. No paid services. Runs on a corporate laptop.

## Architecture

```
User Query
    │
    ▼
Router Agent (intent classification)
    │
    ├─── document_query ──► RAG Agent (FAISS + BM25 hybrid retrieval → Local LLM)
    │
    ├─── live_query ──────► Live Agent (Reddit JSON + Google News RSS → Local LLM)
    │
    └─── export_request ──► Export Agent (RAG → PDF via reportlab)
                                              │
                                              ▼
                                     data/exports/report_*.pdf
```

## Requirements

- Python 3.9 or newer
- ~2 GB disk space (for model downloads)
- Internet connection (only for first-time model download and live queries)

## Quick Start

### 1. Setup

```bash
# Clone or copy this folder to your machine
cd local-agent

# Run setup (creates virtualenv, installs packages)
bash setup.sh          # macOS / Linux / Git Bash
# OR manually:
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

### 2. Ingest Your PDF

Place your PDF anywhere and run:

```bash
python ingest.py --pdf path/to/your_document.pdf
```

This will:
- Extract and chunk the PDF text
- Download the embedding model (~90 MB, once)
- Build FAISS vector index and BM25 keyword index
- Save indexes to `data/index/`

### 3. Run the Interactive CLI

```bash
python main.py
```

Example queries:
```
You: What are the key findings in the report?
You: Summarize the recommendations
You: Latest news about AI regulation
You: Export a PDF report on the main insights
```

### 4. (Optional) Connect to Microsoft Teams

#### a) Register a free Azure Bot

1. Go to https://portal.azure.com → Create Resource → Azure Bot
2. Choose F0 (free) tier
3. Note your **App ID** and **App Password**
4. Edit `.env`:
   ```
   TEAMS_APP_ID=your-app-id
   TEAMS_APP_PASSWORD=your-app-password
   ```

#### b) Expose with ngrok (free account)

```bash
# Install ngrok: https://ngrok.com/download
ngrok http 3978
# Copy the https:// URL shown
```

#### c) Start the bot server

```bash
python bot_server.py
```

#### d) Set the messaging endpoint

In Azure Bot → Configuration → Messaging endpoint:
```
https://<your-ngrok-url>/api/messages
```

#### e) Add to Teams

In Azure Bot → Channels → Add Teams channel

---

## Configuration

Edit `.env` to customize:

| Variable | Default | Description |
|---|---|---|
| `LLM_MODEL_ID` | `TinyLlama/TinyLlama-1.1B-Chat-v1.0` | HuggingFace model ID |
| `EMBEDDING_MODEL_ID` | `sentence-transformers/all-MiniLM-L6-v2` | Embedding model |
| `LLM_DEVICE` | `cpu` | `cpu` or `cuda` (if GPU available) |
| `CHUNK_SIZE` | `500` | PDF chunk size in characters |
| `TOP_K_FINAL` | `5` | Number of chunks to retrieve |
| `BOT_PORT` | `3978` | Teams bot HTTP port |

## Recommended Models (all free, no API key)

| Model | Size | Speed | Quality | Notes |
|---|---|---|---|---|
| `TinyLlama/TinyLlama-1.1B-Chat-v1.0` | ~600 MB | Fast | Good | **Default, best for laptops** |
| `microsoft/phi-2` | ~2.8 GB | Medium | Better | More RAM needed |
| `google/flan-t5-base` | ~250 MB | Very fast | Basic | Very lightweight |

To change model: edit `LLM_MODEL_ID` in `.env`. Model downloads automatically on first use.

## Project Structure

```
local-agent/
├── ingest.py           # Ingest PDF → build search indexes
├── main.py             # Interactive CLI
├── bot_server.py       # Teams bot HTTP server
├── graph.py            # LangGraph agent orchestration
├── config.py           # All configuration (reads .env)
├── agents/
│   ├── router.py       # Intent classifier
│   ├── rag_agent.py    # Document Q&A
│   ├── live_agent.py   # Live news/Reddit fetcher
│   └── export_agent.py # PDF export orchestrator
├── retrieval/
│   ├── document_loader.py   # PDF → chunks
│   ├── vector_store.py      # FAISS semantic search
│   ├── bm25_store.py        # BM25 keyword search
│   └── hybrid_retriever.py  # Merged retrieval
├── llm/
│   └── local_llm.py    # HuggingFace pipeline wrapper
├── export/
│   └── pdf_generator.py # reportlab PDF generation
├── bot/
│   └── teams_bot.py    # Bot Framework handler
├── data/
│   ├── index/          # FAISS + BM25 indexes (auto-created)
│   └── exports/        # Generated PDF reports (auto-created)
├── requirements.txt
├── .env.example
└── setup.sh
```

## Troubleshooting

**"Indexes not found" error**  
→ Run `python ingest.py --pdf your_file.pdf` first.

**Slow responses**  
→ Normal on CPU. TinyLlama takes ~30s per response. Use `phi-2` for better quality if you can wait longer.

**Out of memory**  
→ Switch to `google/flan-t5-base` (250 MB) in `.env`.

**Teams bot not receiving messages**  
→ Check ngrok is running. Verify the messaging endpoint URL in Azure Bot matches your ngrok URL exactly.

**Corporate firewall blocking model downloads**  
→ Download models on a personal machine and copy `~/.cache/huggingface/` to your laptop.
