"""Oqab AI API — provider-neutral, server-side model gateway."""
import os
from typing import Any, Literal
from pathlib import Path
from fastapi.responses import FileResponse

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Oqab AI API", version="0.2.0")
ROOT = Path(__file__).resolve().parents[1]
origins = [x.strip() for x in os.getenv("OQAB_ALLOWED_ORIGINS", "").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    conversation_id: str | None = Field(default=None, max_length=120)
    history: list[ChatMessage] = Field(default_factory=list, max_length=24)
    mode: str = Field(default="chat", pattern="^(chat|agent|image|video)$")

def provider_configured() -> bool:
    return all(os.getenv(k) for k in ("OQAB_MODEL_BASE_URL", "OQAB_MODEL_API_KEY", "OQAB_MODEL_NAME"))

def model_endpoint() -> str:
    base = os.environ["OQAB_MODEL_BASE_URL"].rstrip("/")
    if not base.endswith("/v1"):
        base += "/v1"
    return base + "/chat/completions"

@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(ROOT / "index.html", media_type="text/html")

@app.get("/styles.css", include_in_schema=False)
async def styles_css():
    return FileResponse(ROOT / "styles.css", media_type="text/css")

@app.get("/oqab-theme.css", include_in_schema=False)
async def theme_css():
    return FileResponse(ROOT / "oqab-theme.css", media_type="text/css")

@app.get("/oqab-logo.webp", include_in_schema=False)
async def logo():
    return FileResponse(ROOT / "public" / "oqab-logo.webp", media_type="image/webp")

@app.get("/oqab-mark.svg", include_in_schema=False)
async def legacy_logo():
    return FileResponse(ROOT / "public" / "oqab-mark.svg", media_type="image/svg+xml")

@app.get("/manifest.webmanifest", include_in_schema=False)
async def manifest():
    return FileResponse(ROOT / "manifest.webmanifest", media_type="application/manifest+json")

@app.get("/sw.js", include_in_schema=False)
async def service_worker():
    return FileResponse(ROOT / "sw.js", media_type="application/javascript")

@app.get("/health")
async def health():
    return {"ok": True, "service": "oqab-api", "version": app.version}

@app.get("/v1/capabilities")
async def capabilities():
    configured = provider_configured()
    return {
        "chat": configured,
        "agents": False,
        "image_generation": False,
        "video_generation": False,
        "provider_configured": configured,
        "model": os.getenv("OQAB_MODEL_NAME") if configured else None,
    }

@app.post("/v1/chat")
async def chat(payload: ChatRequest):
    if payload.mode != "chat":
        raise HTTPException(status_code=501, detail=f"{payload.mode} mode is not enabled yet.")
    if not provider_configured():
        raise HTTPException(status_code=503, detail="AI provider is not configured on the server.")
    body: dict[str, Any] = {
        "model": os.environ["OQAB_MODEL_NAME"],
        "messages": [
            {"role": "system", "content": "You are Oqab AI, a helpful Arabic-first assistant. Be clear, accurate, and honest about limitations."},
            *[item.model_dump() for item in payload.history],
            {"role": "user", "content": payload.message},
        ],
        "temperature": 0.7,
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            response = await client.post(
                model_endpoint(),
                headers={"Authorization": f"Bearer {os.environ['OQAB_MODEL_API_KEY']}", "Content-Type": "application/json"},
                json=body,
            )
        response.raise_for_status()
        data = response.json()
        answer = data["choices"][0]["message"]["content"]
        if isinstance(answer, list):
            answer = "\n".join(part.get("text", "") for part in answer if isinstance(part, dict))
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty model response")
        return {"ok": True, "answer": answer, "model": data.get("model", body["model"])}
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="The model provider took too long to respond.")
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        detail = "The model provider rejected the request." if status < 500 else "The model provider is temporarily unavailable."
        raise HTTPException(status_code=502, detail=detail)
    except (httpx.HTTPError, ValueError, KeyError, IndexError):
        raise HTTPException(status_code=502, detail="Could not read a valid response from the model provider.")
