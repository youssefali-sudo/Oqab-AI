# API foundation

The first API boundary lives in `api/index.py` and exposes:

- `GET /health` — process health.
- `GET /v1/capabilities` — reports which capabilities are configured; currently chat requires server-side model settings.
- `POST /v1/chat` — validates a chat request, then returns an explicit not-configured / not-implemented response until a provider adapter is added.

Set `OQAB_ALLOWED_ORIGINS`, `OQAB_MODEL_BASE_URL`, `OQAB_MODEL_API_KEY`, and `OQAB_MODEL_NAME` in the hosting platform's environment settings. Do not commit real credentials. The endpoint intentionally does not pretend to generate responses until the provider adapter and persistence layer are implemented.

For Vercel Python Functions, this file exports `app` as the ASGI application. Validate deployment with `/health` before connecting the browser UI.
