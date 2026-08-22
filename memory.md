# Project Memory & Context Tracker

### 1. Active Configuration State
* **Dataset**: `ai4bharat/MSMARCO-Xl` (Indic Multilingual Information Retrieval).
* **STT Provider Selected**: Sarvam AI API (Primary for Indic queries) with ElevenLabs fallback.
* **Target Latency**: Sub-200ms for retrieval-generation orchestration.
* **Vector Store**: LanceDB / Qdrant Embedded HNSW.

### 2. Architectural Decisions Log
* **Decision**: Adopted 3 chunking layers (Fixed overlap, Semantic distance thresholding, and Metadata-anchored hierarchical chunking) to fulfill rigorous chunking evaluation criteria.
* **Decision**: Deployed a dual guardrail check: Input classification before retrieval + Groundedness verification on context similarity before response rendering.
* **Decision**: Styled the frontend with the Bugatti luxury dashboard theme and full GSAP plugin suite for interactive latency analytics.

### 3. Test & Evaluation Checkpoints
* [ ] Benchmark dataset sample queries ($N \ge 100$).
* [ ] Measure exact P50, P70, P100 latency profiles across all pipeline components.
* [ ] Validate out-of-domain rejection triggers with test adversarial inputs.