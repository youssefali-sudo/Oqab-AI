"""Oqab AI API — authenticated multi-provider chat gateway."""
import os
from typing import Any, Literal
from pathlib import Path
from urllib.parse import urljoin

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Oqab AI API", version="0.4.0")
ROOT = Path(__file__).resolve().parents[1]
origins = [x.strip() for x in os.getenv("OQAB_ALLOWED_ORIGINS", "").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

PROVIDER_SPECS = {
    "openai": ("OpenAI", "https://api.openai.com/v1"),
    "openrouter": ("OpenRouter", "https://openrouter.ai/api/v1"),
    "groq": ("Groq", "https://api.groq.com/openai/v1"),
    "gemini": ("Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai"),
    "mistral": ("Mistral", "https://api.mistral.ai/v1"),
    "cerebras": ("Cerebras", "https://api.cerebras.ai/v1"),
}

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    conversation_id: str | None = Field(default=None, max_length=120)
    history: list[ChatMessage] = Field(default_factory=list, max_length=24)
    provider: str = Field(default="auto", pattern="^(auto|openai|openrouter|groq|gemini|mistral|cerebras|custom)$")
    mode: str = Field(default="chat", pattern="^(chat|agent|image|video)$")

def supabase_configured() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_ANON_KEY"))

def provider_registry() -> list[dict[str, str]]:
    configured = []
    for key, (label, base_url) in PROVIDER_SPECS.items():
        api_key = os.getenv(f"OQAB_{key.upper()}_API_KEY")
        model = os.getenv(f"OQAB_{key.upper()}_MODEL")
        if api_key and model:
            configured.append({"id": key, "name": label, "base_url": base_url, "api_key": api_key, "model": model})
    if all(os.getenv(k) for k in ("OQAB_MODEL_BASE_URL", "OQAB_MODEL_API_KEY", "OQAB_MODEL_NAME")):
        configured.append({
            "id": "custom", "name": "Custom provider",
            "base_url": os.environ["OQAB_MODEL_BASE_URL"].rstrip("/"),
            "api_key": os.environ["OQAB_MODEL_API_KEY"], "model": os.environ["OQAB_MODEL_NAME"],
        })
    return configured

def ordered_providers(selected: str = "auto") -> list[dict[str, str]]:
    registry = provider_registry()
    if selected != "auto":
        preferred = [p for p in registry if p["id"] == selected]
        return preferred + [p for p in registry if p["id"] != selected]
    order = [x.strip().lower() for x in os.getenv("OQAB_AI_PROVIDER_ORDER", "openai,openrouter,groq,gemini,mistral,cerebras,custom").split(",")]
    rank = {name: i for i, name in enumerate(order)}
    return sorted(registry, key=lambda p: rank.get(p["id"], len(rank)))

async def require_user(authorization: str | None) -> dict[str, Any]:
    if not supabase_configured():
        raise HTTPException(status_code=503, detail="Account service is not configured yet.")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sign in to use Oqab AI.")
    token = authorization[7:].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Sign in to use Oqab AI.")
    url = os.environ["SUPABASE_URL"].rstrip("/") + "/auth/v1/user"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(12.0, connect=5.0)) as client:
            response = await client.get(url, headers={
                "apikey": os.environ["SUPABASE_ANON_KEY"],
                "Authorization": f"Bearer {token}",
            })
        if response.status_code == 401:
            raise HTTPException(status_code=401, detail="Your session expired. Please sign in again.")
        response.raise_for_status()
        user = response.json()
        if not isinstance(user, dict) or not user.get("id"):
            raise HTTPException(status_code=401, detail="Could not verify your account.")
        return {"id": user["id"], "email": user.get("email")}
    except HTTPException:
        raise
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Account verification is temporarily unavailable.")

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

@app.get("/v1/auth/config")
async def auth_config():
    configured = supabase_configured()
    return {
        "configured": configured,
        "supabase_url": os.getenv("SUPABASE_URL") if configured else None,
        "supabase_anon_key": os.getenv("SUPABASE_ANON_KEY") if configured else None,
    }

@app.get("/v1/auth/me")
async def auth_me(authorization: str | None = Header(default=None)):
    user = await require_user(authorization)
    return {"ok": True, "user": user}

@app.get("/v1/capabilities")
async def capabilities():
    providers = ordered_providers()
    return {
        "chat": bool(providers) and supabase_configured(),
        "agents": False,
        "image_generation": False,
        "video_generation": False,
        "auth": supabase_configured(),
        "providers": [{"id": p["id"], "name": p["name"], "model": p["model"]} for p in providers],
        "provider_configured": bool(providers),
        "model": providers[0]["model"] if providers else None,
    }

@app.post("/v1/chat")
async def chat(payload: ChatRequest, authorization: str | None = Header(default=None)):
    await require_user(authorization)
    if payload.mode != "chat":
        raise HTTPException(status_code=501, detail=f"{payload.mode} mode is not enabled yet.")
    providers = ordered_providers(payload.provider)
    if not providers:
        raise HTTPException(status_code=503, detail="No AI provider is configured on the server.")
    body: dict[str, Any] = {
        "messages": [
            {"role": "system", "content": "You are Oqab AI, a helpful Arabic-first assistant. Be clear, accurate, and honest about limitations."},
            *[item.model_dump() for item in payload.history],
            {"role": "user", "content": payload.message},
        ],
        "temperature": 0.7,
    }
    failures = []
    async with httpx.AsyncClient(timeout=httpx.Timeout(75.0, connect=12.0)) as client:
        for provider in providers:
            endpoint = provider["base_url"].rstrip("/")
            if not endpoint.endswith("/v1") and provider["id"] == "custom":
                endpoint += "/v1"
            endpoint += "/chat/completions"
            try:
                response = await client.post(
                    endpoint,
                    headers={"Authorization": f"Bearer {provider['api_key']}", "Content-Type": "application/json"},
                    json={**body, "model": provider["model"]},
                )
                response.raise_for_status()
                data = response.json()
                answer = data["choices"][0]["message"]["content"]
                if isinstance(answer, list):
                    answer = "\n".join(part.get("text", "") for part in answer if isinstance(part, dict))
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("Empty model response")
                return {
                    "ok": True, "answer": answer, "provider": provider["id"],
                    "provider_name": provider["name"], "model": data.get("model", provider["model"]),
                    "fallback_used": bool(failures),
                }
            except httpx.TimeoutException:
                failures.append(f"{provider['id']}:timeout")
            except httpx.HTTPStatusError as exc:
                failures.append(f"{provider['id']}:http_{exc.response.status_code}")
            except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
                failures.append(f"{provider['id']}:invalid_response")
    raise HTTPException(status_code=502, detail="All configured AI providers are temporarily unavailable.")
