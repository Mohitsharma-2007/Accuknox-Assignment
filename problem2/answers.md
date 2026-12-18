# Problem Statement 2: AI, LLM Architecture, and Vector Databases

Candidate: Mohit Sharma
Role: AI Security Engineer Trainee, AccuKnox

## 1. Self-Rating

Scale: **A** = can code independently, **B** = can code under supervision, **C** = little or no understanding.

| Area | Rating | Where I have used it |
| :--- | :---: | :--- |
| LLM | A | Built multi-provider LLM runtimes, MCP/tool-calling loops, streaming voice-to-LLM pipelines, hybrid RAG with knowledge-graph memory, and input/output guardrails across AEGIS, BridgeX, and Clause. |
| AI (Applied Systems & Agents) | A | Built Windows UI Automation desktop agents, sandboxed browser automation, multi-agent task runners, and a Python Q-learning simulation for an STM32 line-following robot. |
| ML | A | Written classical ML and NLP pipelines in Python (scikit-learn, NumPy, pandas), TF-IDF and embedding retrieval, anomaly detection, and evaluation scripts, plus healthcare AI work during my IIT Bombay e-Yantra summer internship (eYSIP). |
| Deep Learning | B | Comfortable running, adapting, and deploying PyTorch, ONNX, and CUDA inference stacks (`faster-whisper`, Kokoro-82M ONNX, transformer classifiers in SPIDERWAF). Still building deeper hands-on practice with custom training loops and distributed pre-training from scratch. |

## 2. Production LLM Chatbot Architecture

A prototype chatbot is basically a thin wrapper around a model API call. Once real users, private documents, and tool access are involved, you have to treat the LLM itself as an untrusted, probabilistic component and wrap it in deterministic checks before and after inference.

![Production LLM Chatbot Architecture](./architecture.png)

### How a request moves through the system

1. **API Gateway:** Handles auth (OAuth2 / JWT), TLS, per-tenant rate limits, token quotas, and SSE/WebSocket streaming. Every turn gets a trace ID so the prompt, retrieved chunks, tool calls, and output can be tied together in logs later.
2. **Input Security Gate:** Runs fast pattern and classifier checks for prompt injection and jailbreak attempts before the text hits the context window. Also scrubs secrets and PII (API keys, bearer tokens, Aadhaar/SSN numbers, credit cards) so sensitive strings do not leak to external model providers.
3. **Orchestrator and Router:** Figures out whether the query needs direct Q&A, retrieval, or a tool call, and picks the model tier (small fast model for routing, stronger model for multi-step reasoning). Keeps system instructions strictly separated from user input and retrieved document text so injected instructions inside a fetched page or PDF are treated as data, not commands.
4. **Memory Store:** Keeps a rolling short-term buffer (plus token-aware summaries in Redis or SQLite) for multi-turn context, and stores scoped long-term user facts separately with clear retention and redaction rules.
5. **Hybrid RAG Pipeline:** Offline ingestion loads docs, chunks them (~400 to 600 tokens with overlap), tags metadata (`tenant_id`, `acl_roles`, `source_uri`, `timestamp`), and indexes both dense embeddings and BM25 keywords. Online retrieval combines dense vector search and BM25 (via Reciprocal Rank Fusion), applies RBAC/ABAC filters **before** ranking so unauthorized chunks never enter the prompt, and reranks the top results with citations.
6. **Tool / MCP Sandbox:** Any external API call, database query, or shell tool goes through schema validation, allowlists, least-privilege scoped tokens, and a manual approval step for destructive or state-changing actions.
7. **Model Gateway:** Abstracts cloud APIs and local inference (vLLM, Ollama, ONNX) behind one interface with fallbacks, circuit breakers, prompt caching, and structured JSON/schema decoding where needed.
8. **Output Security Gate and Observability:** Checks claims against retrieved context, attaches citations, and runs output DLP/safety filters before finishing the stream. Logs latency, token spend, guardrail hits, and user feedback into an offline eval suite (golden Q&A sets and red-team prompt-injection tests) so prompt or model changes do not quietly regress.

<details>
<summary>Mermaid source for the diagram above</summary>

```mermaid
flowchart TB
    User["User / Client App"] --> GW["API Gateway<br/>Auth, Rate Limits, SSE Stream, Trace ID"]
    GW --> InGate["Input Security Gate<br/>Prompt Injection Check + PII Scrubbing"]
    InGate --> Orch["Orchestrator & Router<br/>Intent Routing + System Prompt Guard"]

    subgraph Context["Context, Memory & Tooling"]
        direction LR
        Mem["Memory Store<br/>Short-Term Buffer + User History"]
        RAG["Hybrid RAG Pipeline<br/>Vector + BM25 + RBAC Pre-Filter"]
        Tools["Tool / MCP Sandbox<br/>Allowlists + Approval Gate"]
    end

    Orch <--> Mem
    Orch <--> RAG
    Orch <--> Tools

    Orch --> ModelGW["Model Gateway<br/>Cloud API / Local vLLM + Fallback"]
    ModelGW --> OutGate["Output Security Gate<br/>Output DLP + Grounding & Citation Check"]
    OutGate -->|"Streamed Response"| User
    OutGate --> Obs["Observability & Evals<br/>Audit Logs, Latency, Red-Team Tests"]

    style InGate fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    style OutGate fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    style Orch fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    style ModelGW fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    style Context fill:#f8fafc,stroke:#94a3b8,stroke-dasharray: 5 5
    style Mem fill:#ecfeff,stroke:#0891b2,color:#164e63
    style RAG fill:#ecfeff,stroke:#0891b2,color:#164e63
    style Tools fill:#fef3c7,stroke:#d97706,color:#78350f
    style Obs fill:#f0fdf4,stroke:#16a34a,color:#14532d
```

</details>

## 3. Vector Databases

### What a vector database is

Relational databases handle exact filters well (`WHERE user_id = 42`) and inverted indexes (Elasticsearch, FTS5) handle keyword matching well, but neither handles semantic similarity on its own. For example, a query about "unauthorized lateral movement via stolen kubeconfig" should still match a runbook describing "attacker pivoted across pods using leaked cluster credentials" even though the words barely overlap.

A vector database stores dense numeric arrays called embeddings (commonly 384 to 3,072 dimensions from an embedding model) alongside metadata and raw text, then retrieves the nearest vectors using cosine similarity, dot product, or Euclidean ($L_2$) distance.

Exact brute-force scanning gets too slow once you hit millions of vectors, so vector databases rely on Approximate Nearest Neighbor (ANN) indexes:

* **HNSW (Hierarchical Navigable Small World):** A multi-layer proximity graph. Fast (often under 10 ms) with high recall (~95% to 99%), at the cost of higher RAM usage.
* **IVF / IVF-PQ (Inverted File + Product Quantization):** Splits vectors into clusters and compresses sub-vectors into smaller codes to cut memory footprint roughly 4x to 16x with some recall loss.
* **DiskANN / Vamana:** SSD-friendly graph index that keeps good recall at tens or hundreds of millions of vectors without putting everything into RAM.
* **Filtered ANN & Hybrid Search:** Real queries almost always filter by `tenant_id`, `acl_group`, or `timestamp`. Pushing those filters into the graph traversal (instead of filtering after search) avoids empty result sets and keeps recall stable.

### Hypothetical problem

Suppose I am building a **multi-tenant AI SOC and security policy copilot** for **500 enterprise customers**, indexing **25 million chunks** of Kubernetes/KubeArmor runtime policies, CVE advisories, incident playbooks, and sanitized SIEM alerts.

Constraints that drive the database choice:

1. **Strict tenant isolation:** Every query has to filter by `tenant_id` and `rbac_role` before ranking so one customer's chunks can never bleed into another's results.
2. **Hybrid search:** Analysts search exact strings like `CVE-2025-1234`, `syscall:execve`, or `CAP_SYS_ADMIN`, and natural-language descriptions like "container escaping mount namespace". Pure dense vectors miss exact identifiers; pure BM25 misses semantics.
3. **Latency and streaming writes:** Target p95 retrieval under 50 ms while continuously ingesting new alerts and CVEs.
4. **Self-hosted / air-gapped option:** Regulated customers need this running inside their own VPC or air-gapped Kubernetes clusters, not only on a vendor's SaaS cloud.

### Comparing candidates

| Criterion | Qdrant (Chosen) | pgvector (PostgreSQL) | Pinecone | Milvus |
| :--- | :--- | :--- | :--- | :--- |
| Deployment | Self-hosted Docker/K8s (single Rust binary) or managed cloud | Self-hosted or managed Postgres | SaaS only (no air-gap self-host) | Self-hosted K8s (etcd, MinIO, Pulsar) or Zilliz |
| Hybrid search | Native dense + sparse vectors per point with RRF | Possible with `tsvector` + HNSW, more manual tuning | Native dense + sparse | Native dense + BM25 in newer releases |
| Multi-tenant filtering | Filterable HNSW with payload-indexed `tenant_id` graph links | Works well under a few million rows; degrades under heavy selectivity | Namespace isolation | Partition keys + dynamic filtering |
| Memory footprint | Scalar (INT8) and binary quantization plus disk mmap | High RAM for large HNSW indexes; vacuum load on writes | Managed by vendor | Supports DiskANN and quantization, heavier ops footprint |
| Ops complexity | Low (single Rust binary, Raft consensus) | Very low if Postgres is already there, harder to scale past ~25M chunks | Zero ops, but vendor lock-in | High (several external stateful services) |

### Why I picked Qdrant

1. **Air-gapped K8s fit:** Pinecone is out immediately because regulated teams need self-hosted or air-gapped VPC deployment. Compared to Milvus (which brings etcd, MinIO, and a message queue), Qdrant ships as a single Rust binary with Raft consensus, which keeps both ops work and attack surface much smaller.
2. **Tenant-aware HNSW filtering:** Marking `tenant_id` as a tenant payload index lets Qdrant build payload-aware graph links inside HNSW. Traversal stays scoped to the requesting tenant instead of searching globally and throwing away non-matching hits afterward.
3. **Atomic dense + sparse hybrid vectors:** Each point can hold both a dense embedding and a sparse BM25/SPLADE vector in the same record, fused with Reciprocal Rank Fusion. Exact CVE IDs, Linux syscalls, and Kubernetes labels stay sharp alongside semantic matches.
4. **INT8 quantization + mmap:** 25M vectors at 1,024 float32 dimensions take roughly 100 GB raw. Turning on INT8 scalar quantization with full-precision vectors mmap'd on disk usually drops RAM use by about 4x while staying around 98%+ recall and comfortably under the 50 ms p95 target.
5. **Continuous ingestion:** Security feeds never stop updating. Qdrant's write-ahead log and background segment optimizer make new alerts searchable quickly without full index rebuilds.

Trade-off note: if the dataset were under ~1M chunks and the app already lived inside PostgreSQL with heavy relational joins, I would start with `pgvector` and full-text search instead of adding another database before scale actually justified it.
