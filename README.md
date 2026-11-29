# Oqab AI

Oqab AI is an Arabic-first AI workspace with a shared web core and native client shells.

## Current delivery status

- **Web UI:** responsive RTL workspace, navigation, chat composer, preview modes, installable PWA shell, and Oqab visual theme.
- **API:** FastAPI service with a health endpoint, capability discovery, static web-shell delivery, and a server-side OpenAI-compatible chat adapter.
- **Android:** native Android WebView client shell.
- **Windows + Linux:** Tauri 2 desktop shell using the shared web client.
- **Build automation:** GitHub Actions workflow intended to produce Android debug APK and Windows/Linux desktop bundles.

Not yet implemented: account registration, durable conversation storage, agent orchestration, image/video generation, audio, OAuth integrations, billing, and production-grade observability. The Android/desktop wrappers are source foundations; do not treat them as released installers until CI artifacts have built successfully.

## Enable live AI chat

Configure these server-side environment variables in the Vercel project:

- `OQAB_MODEL_BASE_URL` — OpenAI-compatible provider base URL.
- `OQAB_MODEL_API_KEY` — provider key (secret).
- `OQAB_MODEL_NAME` — model identifier.
- `OQAB_ALLOWED_ORIGINS` — optional comma-separated browser origins if the API is called cross-origin.

Never place provider keys in browser code, Android assets, desktop bundles, or Git. The API returns an explicit unavailable response until the three model variables are configured. Image, video, and agent modes remain disabled and are not represented as working.

## Repository layout

- `index.html`, `oqab-theme.css` — web workspace and visual system.
- `api/index.py` — FastAPI routes and provider adapter.
- `public/oqab-mark.svg` — Oqab brand mark.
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
