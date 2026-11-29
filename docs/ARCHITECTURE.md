# Oqab AI architecture

## Guiding rule

One product, one secured API, multiple clients. The browser and native apps never hold provider secrets.

## Proposed services

1. **Identity & workspace** — accounts, sessions, organizations, roles, quotas.
2. **API gateway** — authentication, request validation, rate limits, usage metering.
3. **Model gateway** — provider adapters for text, vision, embeddings, image, speech, and video.
4. **Conversation service** — threads, messages, attachments, streaming responses.
5. **Agent orchestrator** — plans, task queue, tool registry, checkpoints, approvals, and run history.
6. **Integration broker** — OAuth connections and scoped GitHub/Canva/Vercel actions.
7. **Media jobs** — asynchronous generation jobs, status, storage, and signed downloads.
8. **Audit & safety** — permission checks, redaction, audit events, abuse controls.

## Initial implementation direction

- Web client: semantic HTML, CSS, JavaScript (current prototype).
- API: Python + FastAPI or TypeScript + Node; choose one after the first API contract is agreed.
- Data: PostgreSQL for durable records; Redis-compatible queue/cache when background jobs are introduced.
- Object storage: private bucket with expiring signed URLs.
- Desktop: Tauri shell around the web client after API stabilization.
- Android: native Kotlin or a cross-platform client after authentication and API contracts stabilize.

## Agent execution contract

Every tool call must include an authenticated user, workspace, agent run, declared capability, and validated input. Sensitive actions require explicit user approval. Use timeouts, output limits, per-run budgets, and cancellation. Never execute arbitrary generated code on the API server.

## Integrations

Use OAuth where supported. Store tokens encrypted server-side, request minimum scopes, support disconnect/revoke, and log actions. Never ask users to paste long-lived personal access tokens into chat.

## Model providers

Adapters normalize provider-specific request/response formats. Provider availability, pricing, rate limits, and media capabilities differ. The UI must show the selected provider/model and estimated usage when available.
