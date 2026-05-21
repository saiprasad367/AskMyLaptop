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
| 2     | Scanner Layer          | 🔲 Planned    |
| 3     | Parser Layer           | 🔲 Planned    |
| 4     | Chunker                | 🔲 Planned    |
| 5     | Embeddings             | 🔲 Planned    |
| 6     | Vector Database        | 🔲 Planned    |
| 7     | RAG Engine             | 🔲 Planned    |
| 8     | Local LLM              | 🔲 Planned    |
| 9     | Telegram Bot           | 🔲 Planned    |
| 10    | File Watcher           | 🔲 Planned    |

See [`docs/roadmap.md`](docs/roadmap.md) for detailed plans.

---

## Privacy Guarantee

- ✅ All processing happens on your machine
- ✅ No files or content sent to external APIs
- ✅ No telemetry or analytics
- ✅ Your data stays yours

---

## License

MIT © 2025 — AskMyLaptop AI
