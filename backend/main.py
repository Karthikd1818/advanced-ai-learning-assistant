from pathlib import Path
import io, sys
from typing import Literal

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from conversation import initialize_conversation
from agent import run_agent

app = FastAPI(title="AI Learning Assistant API", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[dict] = Field(default_factory=list)

class ChatResponse(BaseModel):
    reply: str
    history: list[dict]
    tool_timings: list[dict] = Field(default_factory=list)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AI Learning Assistant API"}

@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatRequest):

    messages = initialize_conversation()

    for item in body.history[-30:]:
        if item.get("role") in {"user", "assistant"} and isinstance(item.get("content"), str):
            messages.append({
                "role": item["role"],
                "content": item["content"]
            })

    messages.append({
        "role": "user",
        "content": body.message.strip()
    })

    # Collect tool execution timings
    tool_timings = []

    def record_tool_timing(tool_name, elapsed_ms):
        tool_timings.append({
            "tool": tool_name,
            "duration_ms": round(elapsed_ms, 3)
        })

    try:
        reply = run_agent(
            messages,
            on_tool_timing=record_tool_timing
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="The AI service could not complete the request."
        ) from exc

    return ChatResponse(
        reply=reply or "No response received.",
        history=[
            {
                "role": m["role"],
                "content": m.get("content") or ""
            }
            for m in messages
            if m.get("role") == "user" or (
                m.get("role") == "assistant" and not m.get("tool_calls")
            )
        ],
        tool_timings=tool_timings
    )

@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...), language: Literal["English", "Tamil"] = Form(...)):
    try:
        import soundfile as sf
        import numpy as np
        from tinyasr_engine import TinyASREngine
        raw = await audio.read()
        samples, rate = sf.read(io.BytesIO(raw), dtype="float32")
        if samples.ndim == 2:
            samples = np.mean(samples, axis=1)
        if rate != 16000:
            raise HTTPException(status_code=400, detail=f"Expected 16000 Hz audio, got {rate} Hz.")
        # Cache one engine instance for the life of the process.
        if not hasattr(app.state, "asr_engine"):
            app.state.asr_engine = TinyASREngine()
        text = app.state.asr_engine.transcribe(np.ascontiguousarray(samples), language)
        return {"text": text}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}") from exc
