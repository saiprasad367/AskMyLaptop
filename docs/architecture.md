# AskMyLaptop AI — Architecture

## Overview

AskMyLaptop AI is a **privacy-first local AI assistant** that allows users to search their entire laptop using natural language via a Telegram bot interface. Every component runs locally; no data leaves the machine.

---

## High-Level System Diagram

```
┌──────────────┐
│     User     │
└──────┬───────┘
       │ Telegram message
       ▼
┌──────────────────┐
│   Telegram Bot   │  (python-telegram-bot)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Backend Server  │  (async Python event loop)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Query Processor  │  (intent parsing, query rewriting)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Retrieval Engine │  (RAG pipeline)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Vector Database  │  (ChromaDB — local)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│   Local LLM      │  (llama.cpp — Mistral / Phi-3)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│    Response      │  sent back via Telegram
└──────────────────┘
```

---

## Knowledge Creation Pipeline

```
Laptop Files
  │  (PDF, DOCX, TXT, .py, .md, .js, …)
  ▼
Scanner
  │  Discovers files, tracks metadata (mtime, size, hash)
  │  Stores in SQLite (database/)
  ▼
Parser
  │  Extracts plain text from each file type
  ▼
Chunker
  │  Splits text into overlapping chunks (e.g. 512 tokens, 64 overlap)
  ▼
Embeddings
  │  Converts chunks → dense vectors (sentence-transformers local model)
  ▼
Vector Database (ChromaDB)
  │  Persisted to disk; updated incrementally
  ▼
Ready for Retrieval
```

---

## Module Responsibilities

| Module        | Responsibility                                           |
|---------------|----------------------------------------------------------|
| `config/`     | Load, save, validate `config.json`                       |
| `scanner/`    | Recursively discover files; detect additions/changes     |
| `parser/`     | Extract text from PDF, DOCX, TXT, code, Markdown         |
| `chunker/`    | Split text into overlapping chunks                       |
| `embeddings/` | Run local embedding model (sentence-transformers)        |
| `vectordb/`   | Persist & query ChromaDB                                 |
| `rag/`        | Orchestrate retrieval → context → LLM call               |
| `llm/`        | Interface with local LLM via llama-cpp-python            |
| `telegram/`   | Receive messages, route to backend, return answers       |
| `watcher/`    | Monitor file-system events (watchdog); trigger re-index  |
| `database/`   | SQLite store for file metadata & indexing state          |
| `security/`   | User ID verification; input sanitisation                 |
| `logs/`       | Centralised logging (file + coloured console)            |
| `setup/`      | Interactive first-time setup wizard                      |
| `tests/`      | Unit & integration tests (pytest)                        |

---

## Technology Choices

| Concern           | Technology                              | Reason                              |
|-------------------|-----------------------------------------|-------------------------------------|
| Language          | Python 3.10+                            | Ecosystem, libraries, async support |
| Embedding model   | `all-MiniLM-L6-v2` (sentence-transformers) | Fast, local, good quality        |
| Vector DB         | ChromaDB                                | Simple, local, no server needed     |
| LLM               | Mistral 7B / Phi-3 via llama.cpp        | Runs on CPU; privacy-preserving     |
| File watching     | watchdog                                | Cross-platform FS events            |
| Telegram          | python-telegram-bot v21                 | Mature async library                |
| Metadata store    | SQLite                                  | Zero dependency, local              |
| Logging           | Python logging + colorlog               | Structured, leveled logging         |

---

## Data Flow — Query

```
User: "Find my Flask projects"
  │
  ▼
Telegram Bot receives message
  │
  ▼
Security: verify user_id matches config
  │
  ▼
Query Processor: embed query → vector
  │
  ▼
Vector DB: top-k similarity search
  │  returns: [(file_path, chunk_text, score), ...]
  ▼
RAG Engine: build context from top chunks
  │
  ▼
LLM: generate answer with context
  │
  ▼
Telegram Bot: send formatted answer
```

---

## Data Flow — Indexing

```
File added / modified / deleted
  │
  ▼
Watcher detects FS event
  │
  ▼
Scanner: compute hash, check against SQLite
  │
  ▼
Parser: extract text
  │
  ▼
Chunker: split into chunks
  │
  ▼
Embeddings: generate vectors
  │
  ▼
Vector DB: upsert / delete document
  │
  ▼
SQLite: update metadata record
```

---

## Security Model

- Only the configured `telegram_user_id` can interact with the bot
- All paths are validated before scanning (no system directories)
- No network egress; all inference is local
- `config.json` stores the token — protect it like a password

---

## Performance Targets (Phase 10 goal)

| Metric                        | Target      |
|-------------------------------|-------------|
| Query response latency        | < 5 seconds |
| Indexing speed                | > 100 files/min |
| Supported file count          | 100,000+    |
| Memory footprint (idle)       | < 500 MB    |
