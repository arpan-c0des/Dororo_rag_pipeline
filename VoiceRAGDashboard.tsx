"use client";

import React, { useState, useRef, useEffect } from "react";
export default function VoiceRAGDashboard() {
  const [isRecording, setIsRecording] = useState(false);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  
  const ringRef = useRef<HTMLDivElement>(null);
  const p50Ref = useRef<HTMLDivElement>(null);
  const p70Ref = useRef<HTMLDivElement>(null);
  const p100Ref = useRef<HTMLDivElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  // Native recording animation (keeps this component dependency-free).
  useEffect(() => {
    if (!ringRef.current) return;
    ringRef.current.style.transform = isRecording ? "scale(1.15)" : "scale(1)";
    ringRef.current.style.borderColor = isRecording ? "#0047FF" : "#2A2D3A";
  }, [isRecording]);

  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorderRef.current = new MediaRecorder(stream);
    audioChunksRef.current = [];

    mediaRecorderRef.current.ondataavailable = (e) => audioChunksRef.current.push(e.data);
    mediaRecorderRef.current.onstop = sendAudioPayload;
    mediaRecorderRef.current.start();
    setIsRecording(true);
  };

  const stopRecording = () => {
    mediaRecorderRef.current?.stop();
    setIsRecording(false);
  };

  const sendAudioPayload = async () => {
    setLoading(true);
    const audioBlob = new Blob(audioChunksRef.current, { type: "audio/wav" });
    const formData = new FormData();
    formData.append("file", audioBlob, "query.wav");

    try {
      const res = await fetch("http://localhost:8000/api/v1/voice-rag", {
        method: "POST",
        body: formData,
      });
      const result = await res.json();
      setData(result);
      
      if (result.telemetry) {
        if (p50Ref.current) p50Ref.current.textContent = `${result.telemetry.retrieval_latency_ms} ms`;
        if (p70Ref.current) p70Ref.current.textContent = `${result.telemetry.stt_latency_ms} ms`;
        if (p100Ref.current) p100Ref.current.textContent = `${result.telemetry.total_latency_ms} ms`;
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0C10] text-[#F4F6FB] p-8 flex flex-col items-center justify-center font-mono">
      <div className="w-full max-w-4xl border border-[#2A2D3A] bg-[#14161D]/80 backdrop-blur-xl rounded-2xl p-8 shadow-2xl">
        <div className="flex justify-between items-center border-b border-[#2A2D3A] pb-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold tracking-widest text-[#F4F6FB] uppercase">HH Goa 2026 // Task 2</h1>
            <p className="text-xs text-[#00E5FF] tracking-wider">Voice RAG Engine &bull; Sub-200ms Target</p>
          </div>
          <span className="px-3 py-1 bg-[#0047FF]/20 border border-[#0047FF] text-[#0047FF] rounded-full text-xs font-semibold">
            BUGATTI CARBON HUD
          </span>
        </div>

        {/* Action / Recording Section */}
        <div className="flex flex-col items-center my-8">
          <div ref={ringRef} className="p-4 rounded-full border-2 border-[#2A2D3A] flex items-center justify-center transition-all">
            <button
              onClick={isRecording ? stopRecording : startRecording}
              className={`w-20 h-20 rounded-full font-bold uppercase text-xs flex items-center justify-center transition-colors ${
                isRecording ? "bg-red-600 animate-pulse text-white" : "bg-[#0047FF] hover:bg-[#0038cc] text-white"
              }`}
            >
              {isRecording ? "Stop" : "Speak"}
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-4 tracking-wider">
            {loading ? "PROCESSING PIPELINE..." : isRecording ? "LISTENING TO VOICE INPUT..." : "CLICK TO RECORD QUERY"}
          </p>
        </div>

        {/* Telemetry Grid */}
        <div className="grid grid-cols-3 gap-4 my-6">
          <div className="p-4 bg-[#0B0C10] border border-[#2A2D3A] rounded-xl">
            <div className="text-xs text-gray-400">RETRIEVAL (P50)</div>
            <div ref={p50Ref} className="text-xl font-bold text-[#00E5FF] mt-1">-- ms</div>
          </div>
          <div className="p-4 bg-[#0B0C10] border border-[#2A2D3A] rounded-xl">
            <div className="text-xs text-gray-400">STT LATENCY (P70)</div>
            <div ref={p70Ref} className="text-xl font-bold text-[#00E5FF] mt-1">-- ms</div>
          </div>
          <div className="p-4 bg-[#0B0C10] border border-[#2A2D3A] rounded-xl">
            <div className="text-xs text-gray-400">TOTAL E2E (P100)</div>
            <div ref={p100Ref} className="text-xl font-bold text-[#00E5FF] mt-1">-- ms</div>
          </div>
        </div>

        {/* Results & Guardrail Status */}
        {data && (
          <div className="mt-6 p-4 border border-[#2A2D3A] bg-[#0B0C10] rounded-xl space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-xs text-gray-400">QUERY: "{data.transcription}"</span>
              <span className={`text-xs px-2 py-0.5 rounded ${data.grounded ? "bg-green-950 text-green-400 border border-green-700" : "bg-red-950 text-red-400 border border-red-700"}`}>
                {data.refusal ? "GUARDRAIL TRIGGERED" : "GROUNDED"}
              </span>
            </div>
            <div className="text-sm text-gray-200 border-t border-[#2A2D3A] pt-2">{data.response}</div>
          </div>
        )}
      </div>
    </div>
  );
}