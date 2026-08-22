# System Architecture
┌────────────────────────────────────────────────────────┐
              │                 Next.js Frontend Client                │
              │  (Bugatti Design System + GSAP + 21st.dev UI + Audio)   │
              └───────────────┬──────────────────────▲─────────────────┘
                              │ Audio Stream (PCM)   │ Streaming Response / Telemetry
                              ▼                      │
              ┌────────────────────────────────────────────────────────┐
              │                FastAPI / Rust API Gateway              │
              │           (Orchestration, Guardrails & Harness)        │
              └──────┬──────────────────────────────────────────▲──────┘
                     │                                          │
   ┌─────────────────┼─────────────────────────┐                │
   ▼                 ▼                         ▼                │
┌──────────────┐  ┌──────────────────┐  ┌──────────────────────┐   │
│  Sarvam /    │  │ Guardrails Agent │  │ Vector DB (LanceDB / │   │
│  ElevenLabs  │  │ (Llama-Guard /   │  │ Qdrant HNSW Index)   │   │
│  STT Engine  │  │ Strict Semantic) │  │ MSMARCO-Xl Embeds    │   │
└──────┬───────┘  └────────┬─────────┘  └──────────┬───────────┘   │
│                   │                       │               │
└───────────────────┼───────────────────────┘               │
▼                                       │
┌─────────────────────────────────┐              │
│   Fast LLM / SLM Generator      │──────────────┘
│  (Groq Llama-3.3-70B / Cerebras)│
└─────────────────────────────────┘


### Module Breakdown
1. **Frontend & Visualization Layer**:
   * Client audio capture using AudioWorklet (16kHz PCM).
   * Real-time latency waterfall chart (P50/P70/P100) and audio visualizer powered by GSAP.
2. **Ingestion & Dynamic Chunking Pipeline**:
   * Multi-strategy chunker processing `ai4bharat/MSMARCO-Xl`.
   * Dense vector embeddings cached in high-speed vector index with pre-computed HNSW graphs.
3. **Execution Harness & Guardrail Engine**:
   * Two-pass validation: Fast-path toxicity & domain check $\rightarrow$ Contextual groundedness scoring.
   * Model fallback triggers if confidence is below 0.72.
4. **Telemetry & Benchmarking**:
   * OpenTelemetry instrumentation tracking $T_{\text{audio}}$, $T_{\text{stt}}$, $T_{\text{retrieval}}$, $T_{\text{ttft}}$, and $T_{\text{total}}$.