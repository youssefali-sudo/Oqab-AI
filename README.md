# Oqab AI

Oqab AI is an Arabic-first AI workspace with a shared web core and native client shells.

## Current delivery status

- **Web UI:** responsive RTL workspace, navigation, locally saved conversations (up to 40 on this device), contextual chat history, preview modes, installable PWA shell, and the submitted Oqab falcon logo.
- **API:** FastAPI service with a health endpoint, capability discovery, static web-shell delivery, and a server-side OpenAI-compatible chat adapter.
- **Android:** native Android WebView client shell.
- **Windows + Linux:** Tauri 2 desktop shell using the shared web client.
- **Build automation:** GitHub Actions runs API tests and builds an Android debug APK plus Windows/Linux desktop bundles.

Account registration and login are implemented through Supabase Auth and require the project URL + anon key in Vercel. The chat API verifies Supabase access tokens server-side. Multi-provider routing supports the official OpenAI API, OpenRouter, Groq, Google Gemini (OpenAI-compatible endpoint), Mistral, Cerebras, and a custom OpenAI-compatible endpoint, with ordered fallback. Cross-device conversation sync, agent orchestration, image/video generation, audio, OAuth integrations, billing, and production-grade observability are not yet implemented. Local chat history is stored only in the browser/app on the current device; it is not encrypted or synchronized yet. The Android/desktop wrappers are source foundations; do not treat them as released installers until CI artifacts have built successfully.

## Enable live AI chat

Configure these environment variables in Vercel before using account login and live chat:

- `OQAB_OPENAI_API_KEY` — official OpenAI API key (secret).\n- `OQAB_OPENAI_MODEL` — model ID enabled for your OpenAI API account (for example `gpt-4.1-mini`).\n- `OQAB_MODEL_BASE_URL` — optional custom OpenAI-compatible provider base URL.
- `OQAB_MODEL_API_KEY` — provider key (secret).
- `OQAB_MODEL_NAME` — model identifier.
- `OQAB_ALLOWED_ORIGINS` — optional comma-separated browser origins if the API is called cross-origin.

Never place provider keys in browser code, Android assets, desktop bundles, or Git. The API verifies every chat request against Supabase Auth and keeps all model keys server-side. At least one provider key + model pair must be configured. The default router tries providers in the configured order and falls back after a provider error. Image, video, and agent modes remain disabled and are not represented as working.

## Repository layout

- `index.html`, `oqab-theme.css` — web workspace and visual system.
- `api/index.py` — FastAPI routes and provider adapter.
- `public/oqab-logo.webp` — submitted Oqab falcon artwork used as-is in the UI and native app icons.
- `public/oqab-mark.svg` — legacy vector mark kept for compatibility.
- `manifest.webmanifest`, `sw.js` — PWA foundation.
- `apps/android` — Android client shell.
- `apps/desktop` — Tauri 2 Windows/Linux client shell.
- `.github/workflows/build-native.yml` — native build workflow.
- `docs/` — architecture, API, and roadmap.

## Build Android

Open `apps/android` in Android Studio with JDK 17 and Android SDK 35, or run `gradle assembleDebug` with Gradle 8.9. The APK is produced under `app/build/outputs/apk/debug/`.

## Build Windows and Linux

Install Node.js 20+, Rust stable, and the platform prerequisites for Tauri 2. Then:

```sh
cd apps/desktop
npm install
npm run prepare
npm run tauri -- build
```

Build outputs are placed under `apps/desktop/src-tauri/target/release/bundle/`.

## Preview and safety

The current feature branch is a preview. Production deployment, public access settings, provider credentials, and release signing should be reviewed before distribution. Agent actions that publish, delete, spend money, or change permissions must require explicit user approval.

See [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE).
