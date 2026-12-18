# Problem Statement 3: Project Showcase (AEGIS)

![Status: Beta](https://img.shields.io/badge/Status-Beta-d97706)
![Stage: Currently Under Beta](https://img.shields.io/badge/Stage-Currently%20Under%20Beta-f59e0b)
![Platform: Windows](https://img.shields.io/badge/Platform-Windows-0078D6)
![Stack: Electron | TypeScript | Python](https://img.shields.io/badge/Stack-Electron%20%7C%20TypeScript%20%7C%20Python-334155)

> **Status:** Currently under Beta (active development, works on Windows).

## Project Link

* GitHub: [github.com/Mohitsharma-2007/AEGIS](https://github.com/Mohitsharma-2007/AEGIS)

## About AEGIS

AEGIS is a local-first desktop AI app for Windows built with Electron, React, TypeScript, and Python. The agent runtime, memory database, browser control, voice stack, and UI automation all run on your own computer. You drop in your own API key (or use local models like Ollama or LM Studio), and AEGIS handles the rest.

What it does right now (Beta):

* **Desktop and browser control:** Controls Windows apps through UI Automation accessibility trees (with a vision fallback for custom canvases) and drives a Playwright Chromium browser with visible cursor actions and numbered DOM element refs.
* **Local voice stack:** Runs English, Hindi, and Hinglish speech-to-text with `faster-whisper` on CUDA and local text-to-speech with Kokoro-82M ONNX (plus a Piper fallback), with wake word detection and barge-in support.
* **Screen overlay and 2D/3D visuals:** Gives you a full-screen transparent overlay with pen, circle, arrow, and text annotations, a 2D sketchy drawing engine (Rough.js), and interactive inline 3D models (Three.js) cached in SQLite.
* **Local memory and subagents:** Keeps threads, short-term and long-term memories, FTS5 full-text search, 256-dim local embeddings, and a temporal entity graph in SQLite, plus permission-scoped subagents, MCP servers, and Google Workspace CLI integration.
* **Model freedom and safety checks:** Works with cloud providers (OpenRouter, Groq, Gemini, OpenAI, Anthropic, NVIDIA NIM) or local models, and checks shell commands, URLs, app launches, and outbound mail with plain code rules before running them.

## Why It Was Hard (3 Lines)

1. Giving an AI agent Windows UI Automation, shell, browser, and file access is risky, so I had to write command allowlists, metacharacter and eval-flag checks, URL and URI validation, and session bearer token checks in `src/server/security.ts` before any privileged tool runs.
2. Running local CUDA speech-to-text (`faster-whisper`), Kokoro-82M ONNX TTS with English/Hindi code-switching (`services/voice/server.py`), and live 2D/3D screen overlays on one laptop meant fixing Windows cuBLAS/cuDNN DLL loading, audio echo loops, and low-latency streaming across Electron, Node.js, and Python.
3. Building a local memory layer (`src/server/memory.ts`) that mixes SQLite WAL, FTS5 full-text search, 256-dim local embeddings, a temporal graph, audit logs, and secret masking without cloud databases meant handling write locks, schema migrations, and tight prompt budgets.

## Key Modules

| Module | What it handles | Link |
| :--- | :--- | :--- |
| Execution security | Command allowlists, metacharacter and eval-flag checks, URL/URI validation, session token checks | [`src/server/security.ts`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/src/server/security.ts) |
| Local memory engine | SQLite WAL, FTS5, 256-dim vectors, `knowledge_edges` graph, `audit_log`, secret masking | [`src/server/memory.ts`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/src/server/memory.ts) |
| Local GPU voice sidecar | FastAPI service for `faster-whisper` CUDA STT and Kokoro-82M ONNX TTS (with Piper fallback), Windows NVIDIA DLL setup, CORS allowlist | [`services/voice/server.py`](https://github.com/Mohitsharma-2007/AEGIS/blob/master/services/voice/server.py) |
