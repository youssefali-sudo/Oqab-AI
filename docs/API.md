# API and authentication

- `GET /health` — process health.
- `GET /v1/auth/config` — returns whether Supabase is configured and the public URL/anon key needed by the browser Auth client.
- `GET /v1/auth/me` — validates the caller's Supabase access token against Supabase Auth.
- `GET /v1/capabilities` — reports configured model providers and enabled capabilities.
- `POST /v1/chat` — requires a valid Supabase bearer token and routes chat to configured providers with fallback.

## Supabase Auth

Set `SUPABASE_URL` and `SUPABASE_ANON_KEY` in Vercel. The browser uses Supabase Auth endpoints for email/password sign-up and sign-in. The API checks the access token with Supabase for each protected request. Enable email/password in Supabase Authentication settings and configure the site's URL plus redirect URLs.

## AI providers

Each provider is configured server-side with an API key and model identifier:

- `OQAB_OPENAI_API_KEY` + `OQAB_OPENAI_MODEL` (official OpenAI API)\n- `OQAB_OPENROUTER_API_KEY` + `OQAB_OPENROUTER_MODEL`
- `OQAB_GROQ_API_KEY` + `OQAB_GROQ_MODEL`
- `OQAB_GEMINI_API_KEY` + `OQAB_GEMINI_MODEL`
- `OQAB_MISTRAL_API_KEY` + `OQAB_MISTRAL_MODEL`
- `OQAB_CEREBRAS_API_KEY` + `OQAB_CEREBRAS_MODEL`
- Or custom OpenAI-compatible `OQAB_MODEL_BASE_URL`, `OQAB_MODEL_API_KEY`, `OQAB_MODEL_NAME`.

Use `OQAB_AI_PROVIDER_ORDER=openai,openrouter,groq,gemini,mistral,cerebras,custom` to set automatic fallback order. Provider names/models are returned by capabilities; API keys are never returned.

The frontend can choose a provider or use automatic routing. The API validates the account first, then tries the selected provider followed by the other configured providers. Provider errors do not expose upstream response bodies or credentials.

## Security notes

- Never commit API keys or service-role keys.
- The Supabase anon/publishable key is intended for browser use; the service-role key must never be exposed.
- Every chat request requires a valid Supabase access token.
- Use strong Supabase Auth policies and enable email confirmation as desired.
- Configure `OQAB_ALLOWED_ORIGINS` only if the browser and API are hosted on different origins.
