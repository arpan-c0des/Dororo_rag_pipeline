import time
import requests
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from indexer import VectorDBManager

app = FastAPI(title="HH Goa 2026 Voice RAG Harness")
db_manager = VectorDBManager()

SARVAM_API_KEY = "YOUR_SARVAM_API_KEY"
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
SIMILARITY_THRESHOLD = 0.65

class Telemetry(BaseModel):
    stt_latency_ms: float
    retrieval_latency_ms: float
    generation_latency_ms: float
    total_latency_ms: float

class RAGResponse(BaseModel):
    query: str
    transcription: str
    response: str
    grounded: bool
    refusal: bool
    context_chunks: List[str]
    telemetry: Telemetry

# Guardrail 1: Input Check
def check_input_guardrail(text: str) -> bool:
    prohibited_keywords = ["exploit", "hack", "bypass", "jailbreak", "drop table"]
    return not any(kw in text.lower() for kw in prohibited_keywords)

# Guardrail 2: Context Grounding / Faithfulness
def check_context_grounding(similarity_distance: float) -> bool:
    # LanceDB cosine distance: lower is more similar (1 - distance = cosine similarity)
    return (1.0 - similarity_distance) >= SIMILARITY_THRESHOLD

# STT Handler (Sarvam API)
def transcribe_audio_sarvam(audio_bytes: bytes) -> tuple[str, float]:
    start = time.perf_counter()
    url = "https://api.sarvam.ai/speech-to-text"
    files = {"file": ("audio.wav", audio_bytes, "audio/wav")}
    headers = {"api-subscription-key": SARVAM_API_KEY}
    
    response = requests.post(url, files=files, headers=headers, timeout=5)
    stt_time = (time.perf_counter() - start) * 1000
    
    if response.status_code == 200:
        return response.json().get("transcript", ""), stt_time
    return "Fallback: Could not transcribe", stt_time

# Harness LLM Invocation with Fallback
def run_model_harness(prompt: str, context: str) -> tuple[str, float]:
    start = time.perf_counter()
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "Answer strictly based on the provided context. If the context does not support the answer, refuse politely."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuery: {prompt}"}
        ],
        "temperature": 0.1,
        "max_tokens": 150
    }
    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers, timeout=3)
        gen_time = (time.perf_counter() - start) * 1000
        if res.status_code == 200:
            return res.json()["choices"][0]["message"]["content"], gen_time
    except Exception:
        pass
    
    gen_time = (time.perf_counter() - start) * 1000
    return "Error generating response from LLM harness.", gen_time

@app.post("/api/v1/voice-rag", response_model=RAGResponse)
async def voice_rag_pipeline(file: UploadFile = File(...)):
    total_start = time.perf_counter()
    audio_bytes = await file.read()
    
    # 1. Speech-to-Text
    transcript, stt_ms = transcribe_audio_sarvam(audio_bytes)
    
    # 2. Input Guardrail
    if not check_input_guardrail(transcript):
        total_ms = (time.perf_counter() - total_start) * 1000
        return RAGResponse(
            query=transcript,
            transcription=transcript,
            response="Request blocked: Input violates safety guardrails.",
            grounded=False,
            refusal=True,
            context_chunks=[],
            telemetry=Telemetry(stt_latency_ms=stt_ms, retrieval_latency_ms=0, generation_latency_ms=0, total_latency_ms=total_ms)
        )
    
    # 3. Vector Retrieval & Latency
    retrieval_start = time.perf_counter()
    results = db_manager.search(transcript, top_k=2)
    retrieval_ms = (time.perf_counter() - retrieval_start) * 1000
    
    # 4. Context Grounding Check
    top_distance = results["_distance"].iloc[0] if not results.empty else 1.0
    is_grounded = check_context_grounding(top_distance)
    
    if not is_grounded:
        total_ms = (time.perf_counter() - total_start) * 1000
        return RAGResponse(
            query=transcript,
            transcription=transcript,
            response="I cannot find sufficient grounded information in the dataset to answer this query.",
            grounded=False,
            refusal=True,
            context_chunks=[],
            telemetry=Telemetry(stt_latency_ms=stt_ms, retrieval_latency_ms=retrieval_ms, generation_latency_ms=0, total_latency_ms=total_ms)
        )
    
    # 5. Generation
    context_str = "\n".join(results["text"].tolist())
    answer, gen_ms = run_model_harness(transcript, context_str)
    total_ms = (time.perf_counter() - total_start) * 1000
    
    return RAGResponse(
        query=transcript,
        transcription=transcript,
        response=answer,
        grounded=True,
        refusal=False,
        context_chunks=results["text"].tolist(),
        telemetry=Telemetry(
            stt_latency_ms=round(stt_ms, 2),
            retrieval_latency_ms=round(retrieval_ms, 2),
            generation_latency_ms=round(gen_ms, 2),
            total_latency_ms=round(total_ms, 2)
        )
    )