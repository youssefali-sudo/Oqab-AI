"""Oqab AI API foundation. Provider credentials stay server-side."""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Oqab AI API", version="0.1.0")
origins = [x.strip() for x in os.getenv("OQAB_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:8000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    conversation_id: str | None = Field(default=None, max_length=120)
    mode: str = Field(default="chat", pattern="^(chat|agent|image|video)$")

@app.get("/health")
async def health():
    return {"ok": True, "service": "oqab-api", "version": app.version}

@app.get("/v1/capabilities")
async def capabilities():
    configured = bool(os.getenv("OQAB_MODEL_BASE_URL") and os.getenv("OQAB_MODEL_API_KEY") and os.getenv("OQAB_MODEL_NAME"))
    return {"chat": configured, "agents": False, "image_generation": False, "video_generation": False, "provider_configured": configured}

@app.post("/v1/chat")
async def chat(payload: ChatRequest):
    if not (os.getenv("OQAB_MODEL_BASE_URL") and os.getenv("OQAB_MODEL_API_KEY") and os.getenv("OQAB_MODEL_NAME")):
        raise HTTPException(status_code=503, detail="Model provider is not configured. Set OQAB_MODEL_BASE_URL, OQAB_MODEL_API_KEY, and OQAB_MODEL_NAME on the server.")
    raise HTTPException(status_code=501, detail="Provider adapter is not implemented yet. This endpoint is a safe integration boundary.")
