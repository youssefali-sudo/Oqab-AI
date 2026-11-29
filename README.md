# Oqab AI

**Oqab AI** is an extensible, multi-platform AI workspace built around one web-first core.

> Current status: **Foundation / UI prototype**. The repository currently ships the responsive web shell and product architecture. Live AI inference, image/video generation, agent execution, OAuth integrations, and native desktop/mobile packages are planned integrations—not claimed as working yet.

## Product vision

- Arabic-first, RTL-ready chat workspace with multilingual support.
- Provider-neutral model gateway for chat, vision, image, audio, and video models.
- Agent orchestration with scoped tools, task plans, approvals, and audit logs.
- Studio for generated media and project assets.
- Integrations for GitHub, Canva, Vercel, and other services through OAuth and least-privilege scopes.
- Shared API powering Web, Windows, Linux, and Android clients.

## Repository map

- `index.html` — responsive web application shell (demo mode).
- `public/oqab-mark.svg` — original vector mark inspired by the supplied eagle silhouette.
- `manifest.webmanifest` and `sw.js` — installable PWA foundation.
- `docs/ARCHITECTURE.md` — system boundaries and service design.
- `docs/ROADMAP.md` — staged delivery plan.
- `SECURITY.md` — security principles.

## Run locally

Open `index.html` in a browser, or serve the repository with any static HTTP server. Deploy the root directory to Vercel as a static site.

## Important

Do not put API keys, OAuth secrets, or private tokens in browser code or Git. Real providers must be called from a secured backend. Model access and media generation may incur provider costs. Oqab AI will use adapters so providers can be changed without rebuilding the product.

## Languages and extensibility

The core is not tied to one programming language. The web client uses HTML, CSS, and JavaScript. Backend services can use Python or TypeScript initially, while isolated workers can later support other runtimes where useful. We will add languages based on tested adapters and real product needs—not claim support for every language that exists.

## License

See [LICENSE](LICENSE).
