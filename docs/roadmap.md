# AskMyLaptop AI — Development Roadmap

## Vision

Build a fully local, privacy-preserving AI search assistant for laptops that operates entirely through a Telegram interface.

---

## Phase 0 — Foundation & Structure ✅

**Goal:** Clean, scalable repository skeleton.

- [x] Create all module directories
- [x] Write `requirements.txt` (dependency manifest)
- [x] Write `main.py` (entry point)
- [x] Write `README.md`
- [x] Write `docs/architecture.md`
- [x] Write `docs/roadmap.md`

**No AI. No Telegram. No database. Structure only.**

---

## Phase 1 — Configuration System ✅

**Goal:** Persistent, validated user configuration.

- [x] `config/config_manager.py` — load / save / validate config
- [x] `setup/setup_wizard.py` — interactive first-time setup
- [x] `logs/logger.py` — centralised logging
- [x] `config/config.json` generated at runtime

**No file scanning yet. No AI yet.**

---

## Phase 2 — Scanner Layer 🔲

**Goal:** Discover and catalogue all files in configured paths.

- [ ] `scanner/file_scanner.py` — recursive directory walk
- [ ] `scanner/file_filter.py` — include/exclude patterns
- [ ] `database/metadata_store.py` — SQLite schema & CRUD
- [ ] `scanner/change_detector.py` — hash-based change detection
- [ ] `scanner/__init__.py`

**Deliverable:** Running `python -m scanner` lists all scannable files.

---

## Phase 3 — Parser Layer 🔲

**Goal:** Extract plain text from every supported file type.

- [ ] `parser/pdf_parser.py` — PyPDF2 / pdfplumber
- [ ] `parser/docx_parser.py` — python-docx
- [ ] `parser/txt_parser.py` — plain text / markdown
- [ ] `parser/code_parser.py` — source code files
- [ ] `parser/parser_factory.py` — route files to correct parser
- [ ] `parser/__init__.py`

**Deliverable:** Given any file path, return its plain-text content.

---

## Phase 4 — Chunker 🔲

**Goal:** Split documents into LLM-friendly chunks.

- [ ] `chunker/text_chunker.py` — sliding window chunking
- [ ] `chunker/overlap_strategy.py` — configurable overlap
- [ ] `chunker/__init__.py`

**Deliverable:** Any text string → list of overlapping chunks.

---

## Phase 5 — Embeddings 🔲

**Goal:** Convert text chunks into dense vectors locally.

- [ ] `embeddings/embedding_model.py` — wrap sentence-transformers
- [ ] `embeddings/batch_embedder.py` — batch embed with progress bar
- [ ] `embeddings/__init__.py`

**Model:** `all-MiniLM-L6-v2` (runs on CPU, ~80 MB)

**Deliverable:** List of strings → numpy array of vectors.

---

## Phase 6 — Vector Database 🔲

**Goal:** Persist and query embeddings locally.

- [ ] `vectordb/chroma_store.py` — ChromaDB wrapper
- [ ] `vectordb/indexer.py` — upsert / delete documents
- [ ] `vectordb/retriever.py` — top-k similarity search
- [ ] `vectordb/__init__.py`

**Deliverable:** Index a folder; query returns top matching file chunks.

---

## Phase 7 — RAG Engine 🔲

**Goal:** Combine retrieval + LLM into coherent answers.

- [ ] `rag/query_processor.py` — parse & embed user query
- [ ] `rag/context_builder.py` — assemble prompt context from chunks
- [ ] `rag/response_formatter.py` — format answer with file paths
- [ ] `rag/__init__.py`

**Deliverable:** User query → retrieved context → formatted answer.

---

## Phase 8 — Local LLM 🔲

**Goal:** Integrate a local language model for answer generation.

- [ ] `llm/llm_interface.py` — abstract interface
- [ ] `llm/llama_backend.py` — llama-cpp-python integration
- [ ] `llm/prompt_templates.py` — system & user prompts
- [ ] `llm/__init__.py`

**Model options:** Mistral 7B GGUF / Phi-3-mini GGUF

**Deliverable:** Given context + query → coherent natural language answer.

---

## Phase 9 — Telegram Bot 🔲

**Goal:** Provide the chat interface.

- [ ] `telegram/bot_handler.py` — message routing
- [ ] `telegram/command_handler.py` — /start /help /status /reindex
- [ ] `telegram/message_formatter.py` — Markdown formatting
- [ ] `telegram/__init__.py`

**Deliverable:** Chat with the assistant through Telegram.

---

## Phase 10 — File Watcher & Continuous Learning 🔲

**Goal:** Automatically update the index when files change.

- [ ] `watcher/fs_watcher.py` — watchdog event handler
- [ ] `watcher/event_queue.py` — debounced update queue
- [ ] `watcher/__init__.py`

**Deliverable:** Add/modify/delete a file → index updates within 60 seconds.

---

## Phase 11 — Security & Hardening 🔲

- [ ] `security/access_control.py` — Telegram user ID whitelist
- [ ] `security/input_validator.py` — query sanitisation
- [ ] `security/rate_limiter.py` — per-user request rate limiting

---

## Phase 12 — Testing Suite 🔲

- [ ] Unit tests for each module (`tests/unit/`)
- [ ] Integration tests for full pipeline (`tests/integration/`)
- [ ] Pytest configuration (`pytest.ini`)
- [ ] Coverage reporting

---

## Future Ideas (Post v1.0)

| Idea | Description |
|------|-------------|
| Web UI | Local browser dashboard as alternative to Telegram |
| Multi-user | Separate vector stores per user account |
| Smart summaries | Auto-summarise long documents on first index |
| Image search | OCR + CLIP embeddings for images and screenshots |
| Email indexing | Scan local Thunderbird / Outlook `.mbox` files |
| Calendar integration | Answer questions about scheduled events |

---

## Release Milestones

| Milestone | Phases Required | Target |
|-----------|----------------|--------|
| v0.1 Alpha | 0–3 | Structure + Config + Scan + Parse |
| v0.2 Beta | 4–6 | Full indexing pipeline |
| v0.3 Beta | 7–8 | RAG + local LLM |
| v1.0 Release | 9–10 | Telegram + live watcher |
| v1.1 | 11–12 | Security + tests |
