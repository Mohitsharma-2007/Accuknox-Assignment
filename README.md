# AccuKnox AI Security Engineer Trainee Assignment

Candidate: Mohit Sharma
Role: AI Security Engineer Trainee (New Grad)
Resume: [resume/Mohit_Sharma_Resume.pdf](./resume/Mohit_Sharma_Resume.pdf)
GitHub: [github.com/Mohitsharma-2007](https://github.com/Mohitsharma-2007)

## Quick Links

| Section | What is inside | Path |
| :--- | :--- | :--- |
| Problem 1.1 | Fetch books JSON from Open Library API, save to SQLite, print table | [`problem1/books.py`](./problem1/books.py) |
| Problem 1.2 | Fetch student scores from API, compute average, plot bar chart | [`problem1/scores.py`](./problem1/scores.py) |
| Problem 1.3 | Validate CSV user rows, skip duplicates/bad emails, save to SQLite | [`problem1/users.py`](./problem1/users.py) |
| Problem 1.4 | Most complex Python code (AEGIS local GPU voice server) | [`AEGIS/services/voice/server.py`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/services/voice/server.py) |
| Problem 1.5 | Most complex DB code (AEGIS SQLite WAL + FTS5 + vectors + graph) | [`AEGIS/src/server/memory.ts`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/src/server/memory.ts) |
| Problem 2 | Self-rating, LLM chatbot architecture diagram, vector DB choice | [`problem2/answers.md`](./problem2/answers.md) |
| Problem 3 | AEGIS project overview (currently under Beta), link, and 3 hard parts | [`problem3/project.md`](./problem3/project.md) |
| Resume | Latest PDF resume | [`resume/Mohit_Sharma_Resume.pdf`](./resume/Mohit_Sharma_Resume.pdf) |

## Problem 1: Python & SQLite Coding

### 1.1 Books API to SQLite
* Code: [`problem1/books.py`](./problem1/books.py) | DB: [`problem1/books.db`](./problem1/books.db)
* Assumptions: Uses Open Library's public search endpoint (`openlibrary.org/search.json`, no API key needed), defaults missing authors to `"Unknown"`, and uses parameterized SQL with `ON CONFLICT(work_key) DO UPDATE` so re-running does not create duplicate rows.

![books.py terminal output](./problem1/screenshots/books_output.png)

### 1.2 Student Scores API & Bar Chart
* Code: [`problem1/scores.py`](./problem1/scores.py)
* Assumptions: No fixed student scores URL was given in the prompt, so the script starts a small local JSON server so `requests.get()` runs cleanly anywhere. It calculates the average (`83.40` across 10 students) and plots above-average and below-average scores with a dashed average line.

![Student test scores bar chart](./problem1/screenshots/scores_chart.png)

### 1.3 CSV Users to SQLite
* Code: [`problem1/users.py`](./problem1/users.py) | Input: [`problem1/users.csv`](./problem1/users.csv) | DB: [`problem1/users.db`](./problem1/users.db)
* Assumptions: Email is treated as case-insensitive `UNIQUE`. `users.csv` includes 10 valid rows, 1 duplicate email, and 1 malformed email to test regex validation and `INSERT OR IGNORE`.

![users.py terminal output](./problem1/screenshots/users_output.png)

### 1.4 Most Complex Python Code
* [AEGIS `services/voice/server.py`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/services/voice/server.py)
* 841-line FastAPI service running `faster-whisper` (CUDA) speech-to-text, Kokoro-82M ONNX and Piper TTS with English/Hindi code-switching, dynamic Windows cuBLAS/cuDNN DLL wiring, audio streaming, and a strict CORS allowlist.

### 1.5 Most Complex Database Code
* [AEGIS `src/server/memory.ts`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/src/server/memory.ts)
* 1,818-line local-first database engine combining SQLite WAL mode, FTS5 full-text search, 256-dim local vector similarity search, a temporal `knowledge_edges` entity graph, durable job queues, `audit_log` tracking, and secret masking.

## Problem 2: AI / LLM Architecture & Vector Databases

Full write-up: [`problem2/answers.md`](./problem2/answers.md)

* **Self-Ratings:** LLM: **A** | AI: **A** | ML: **A** | Deep Learning: **B**
* **Chatbot Architecture:** Treats the LLM as an untrusted component wrapped in an input security gate (injection checks + PII scrubbing), system/user prompt separation, RBAC-filtered hybrid RAG, sandboxed MCP tools, output DLP and grounding checks, plus audit logs and red-team evals.
* **Vector Database:** Chose **Qdrant** for a hypothetical 25M-chunk multi-tenant AI SOC copilot because it runs as a single self-hosted Rust binary (fits air-gapped Kubernetes), supports native `tenant_id` filterable HNSW, stores dense + BM25 sparse vectors atomically for exact CVE/syscall matches, and cuts RAM ~4x with INT8 quantization.

![Production LLM Chatbot Architecture](./problem2/architecture.png)

## Problem 3: Project Showcase (AEGIS)

![Status: Beta](https://img.shields.io/badge/Status-Beta-d97706) ![Stage: Currently Under Beta](https://img.shields.io/badge/Stage-Currently%20Under%20Beta-f59e0b) ![Platform: Windows](https://img.shields.io/badge/Platform-Windows-0078D6)

Full details: [`problem3/project.md`](./problem3/project.md)
GitHub: [github.com/Mohitsharma-2007/AEGIS](https://github.com/Mohitsharma-2007/AEGIS)

**What AEGIS is:** A local-first desktop AI app for Windows built with Electron, React, TypeScript, and Python. Currently under Beta, it runs desktop UI automation, a Playwright browser with visible cursor actions, local CUDA speech-to-text and TTS (English, Hindi, Hinglish), a 2D/3D screen drawing overlay, and SQLite memory (FTS5 + local embeddings + entity graph) directly on your machine. You plug in your own model key or run local models like Ollama.

Why it was hard (3 lines):
1. Giving an AI agent Windows UI Automation, shell, browser, and file access is risky, so I had to write command allowlists, metacharacter and eval-flag checks, URL and URI validation, and session bearer token checks in `src/server/security.ts` before any privileged tool runs.
2. Running local CUDA speech-to-text (`faster-whisper`), Kokoro-82M ONNX TTS with English/Hindi code-switching (`services/voice/server.py`), and live 2D/3D screen overlays on one laptop meant fixing Windows cuBLAS/cuDNN DLL loading, audio echo loops, and low-latency streaming across Electron, Node.js, and Python.
3. Building a local memory layer (`src/server/memory.ts`) that mixes SQLite WAL, FTS5 full-text search, 256-dim local embeddings, a temporal graph, audit logs, and secret masking without cloud databases meant handling write locks, schema migrations, and tight prompt budgets.

## Run Locally

```bash
git clone https://github.com/Mohitsharma-2007/Accuknox-Assignment.git
cd Accuknox-Assignment/problem1
pip install -r requirements.txt

python books.py
python scores.py
python users.py
```
