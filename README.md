# AskMyLaptop AI

> **Privacy-first local AI assistant** — search your entire laptop with natural language through Telegram.

---

## What Is This?

AskMyLaptop AI lets you ask questions like:

```
Where is my resume?
Find my Flask projects.
Which PDF contains Deloitte internship information?
Show all machine learning projects.
Find documents related to ECG analysis.
```

Everything runs **100% locally on your machine**.  
No files are uploaded. No cloud. No external indexing.

---

## Architecture

```
User
 ↓
Telegram Bot
 ↓
Backend Server
 ↓
Query Processor
 ↓
Retrieval Engine (RAG)
 ↓
Vector Database (ChromaDB)
 ↓
Local LLM
 ↓
Response
```

### Knowledge Creation Pipeline

```
Laptop Files (PDF, DOCX, TXT, Code, Markdown)
 ↓
Scanner (discover & watch files)
 ↓
Parser (extract plain text)
 ↓
Chunker (split into chunks)
 ↓
Embeddings (semantic vectors)
 ↓
Vector Database (store & search)
```

---

## Project Structure

```
askmylaptop/
├── config/         Configuration management
├── scanner/        File discovery & change tracking
├── parser/         PDF, DOCX, TXT, code parsers
├── chunker/        Text chunking strategies
├── embeddings/     Local embedding model
├── vectordb/       ChromaDB integration
├── rag/            Retrieval-Augmented Generation
├── llm/            Local LLM (llama.cpp) interface
├── telegram/       Telegram bot handler
├── watcher/        File-system event monitor
├── database/       SQLite metadata store
├── security/       Access control & validation
├── logs/           Logging infrastructure
├── setup/          First-time setup wizard
├── tests/          Unit & integration tests
├── docs/           Architecture & roadmap docs
├── requirements.txt
├── setup.py        Setup entry point
└── main.py         Application entry point
```

---

## Installation

### Prerequisites

- Python 3.10+
- A Telegram bot token (create one via [@BotFather](https://t.me/BotFather))
- Your Telegram user ID

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-username/AskMyLaptop.git
cd AskMyLaptop

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the setup wizard
python setup.py

# 5. Start the assistant
python main.py
```

---

## Configuration

The setup wizard stores your configuration at `config/config.json`:

```json
{
  "telegram_token": "your-bot-token",
  "telegram_user_id": "your-user-id",
  "scan_paths": [
    "C:/Users/YourName/Documents",
    "C:/Users/YourName/Desktop",
    "C:/Users/YourName/Downloads"
  ]
}
```

To reconfigure at any time, run:

```bash
python setup.py
```

---

## Development Roadmap

| Phase | Component              | Status        |
|-------|------------------------|---------------|
| 0     | Foundation & Structure | ✅ Complete   |
| 1     | Configuration System   | ✅ Complete   |
| 2     | Scanner Layer          | ✅ Complete   |
| 3     | Parser Layer           | ✅ Complete   |
| 4     | Chunker                | 🔲 Planned    |
| 5     | Embeddings             | 🔲 Planned    |
| 6     | Vector Database        | 🔲 Planned    |
| 7     | RAG Engine             | 🔲 Planned    |
| 8     | Local LLM              | 🔲 Planned    |
| 9     | Telegram Bot           | 🔲 Planned    |
| 10    | File Watcher           | 🔲 Planned    |

See [`docs/roadmap.md`](docs/roadmap.md) for detailed plans.

---

## Phase 2 — Scanner Layer ✅

Builds the "file map" of your laptop. No content is read.

**Files created:**

| File | Role |
|------|------|
| `scanner/filters.py` | Skip lists: `.git`, `node_modules`, `__pycache__`, `.pyc`, etc. |
| `scanner/metadata.py` | `extract_metadata()` — reads `os.stat()`, returns typed dict |
| `scanner/scanner.py` | `walk_directory()` using `os.scandir()` — handles `PermissionError` gracefully |
| `scanner/scanner_service.py` | `scan_all()` — orchestrates walk → metadata → SQLite upsert |
| `database/db_manager.py` | SQLite `files` table: WAL mode, upsert, indexes on path & extension |

**SQLite schema (`files` table):**

```sql
CREATE TABLE files (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    filename         TEXT NOT NULL,
    extension        TEXT NOT NULL,
    absolute_path    TEXT NOT NULL UNIQUE,
    size_bytes       INTEGER NOT NULL DEFAULT 0,
    created_time     TEXT,
    modified_time    TEXT,
    parent_directory TEXT,
    indexed_at       TEXT NOT NULL DEFAULT (datetime('now', 'utc'))
);
```

**CLI commands added:**

```bash
python main.py scan              # index configured directories
python main.py summary           # file count, total size, top extensions
python main.py find <name>       # find files by partial name
python main.py ext <.ext>        # list all files of an extension
```

**Tests:** 27 unit tests — `tests/test_phase2_scanner.py` — all passing ✅

---

## Phase 3 — Parser Layer ✅

Converts indexed files into machine-readable plain text. No AI, no embeddings.

**Files created:**

| File | Role |
|------|------|
| `parser/base_parser.py` | Abstract `BaseParser` interface |
| `parser/normalizer.py` | Text normalization: null bytes, whitespace, Unicode NFC |
| `parser/pdf_parser.py` | PDF via PyMuPDF — multi-page, handles encrypted/corrupt |
| `parser/docx_parser.py` | DOCX via python-docx — paragraphs + table cells |
| `parser/text_parser.py` | .txt .md .csv .json .xml — multi-encoding fallback chain |
| `parser/code_parser.py` | .py .java .js .html .css .ts etc — raw source text |
| `parser/parser_factory.py` | Factory pattern — maps 35+ extensions to cached parsers |
| `parser/parser_service.py` | Orchestrator: pending files → parse → normalize → upsert |

**SQLite schema (`documents` table):**

```sql
CREATE TABLE documents (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    file_id           INTEGER NOT NULL UNIQUE REFERENCES files(id) ON DELETE CASCADE,
    extracted_text    TEXT,
    text_length       INTEGER NOT NULL DEFAULT 0,
    extraction_status TEXT NOT NULL DEFAULT 'PENDING',  -- OK | EMPTY | FAILED | SKIPPED
    last_extracted    TEXT NOT NULL DEFAULT (datetime('now', 'utc')),
    parser_name       TEXT
);
```

**Supported file types:**

`.pdf` · `.docx` · `.txt` · `.md` · `.rst` · `.csv` · `.json` · `.xml` · `.yaml` · `.toml` · `.py` · `.java` · `.js` · `.ts` · `.jsx` · `.tsx` · `.html` · `.css` · `.sh` · `.go` · `.rs` · `.rb` · `.c` · `.cpp` · `.ipynb`

**CLI commands added:**

```bash
python main.py parse              # extract text from all indexed files
python main.py document-stats     # show extraction statistics
python main.py search <keyword>   # keyword search inside extracted text
```

**Smart re-parse logic:** Only files whose `modified_time` is newer than `last_extracted` are re-processed. Unchanged files are skipped automatically.

**Error handling:** Corrupt, password-protected, or unreadable files are marked `status=FAILED` and never crash the pipeline.

**Tests:** 53 unit tests — `tests/test_phase3_parsers.py` — all passing ✅  
**Combined total: 80/80 tests passing** across Phases 2 & 3.

---

## Privacy Guarantee

- ✅ All processing happens on your machine
- ✅ No files or content sent to external APIs
- ✅ No telemetry or analytics
- ✅ Your data stays yours

---

## License

MIT © 2025 — AskMyLaptop AI
