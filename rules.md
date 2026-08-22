# Engineering & System Rules

### 1. Latency & Performance Guardrails
* **Sub-200ms Retrieval + Orchestration Target**: Keep STT roundtrip, vector lookup, and initial token dispatch within minimal time.
* **Vector Indexing**: Use in-memory quantization (PQ/SQ) or local memory-mapped vector DBs (e.g., LanceDB / Qdrant) with HNSW indices.
* **Zero Synchronous Blocking**: All I/O operations must be fully asynchronous (AsyncIO / Tokio).

### 2. RAG & Chunking Rules
* **No Naive Chunking**: Dataset ingestion must support at least 3 chunking strategies (Sliding Window, Semantic Breakpoint, Metadata-Aware Hierarchical).
* **Groundedness Requirement**: If vector similarity score for top-3 retrieved chunks is $< 0.65$, reject generation and output the refusal response.

### 3. Harness & Fault Tolerance
* **Structured Outputs**: All LLM queries inside the harness must enforce JSON schema outputs using structured decoding or function calling.
* **Retry Policy**: Maximum 2 retries on API timeouts with exponential backoff ($50\text{ms} \rightarrow 100\text{ms}$).

### 4. UI & Frontend Standard
* Utilize **Bugatti-inspired dark/metallic minimalism** (`npx getdesign@latest add bugatti`).
* Components installed via `npx @21st-dev/cli install-skill` and frontend refinement via `Leonxlnx/taste-skill`.
* All reactive animations (waveforms, charts, cards) must register and utilize GSAP plugins.