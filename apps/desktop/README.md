# Oqab AI Desktop (Windows + Linux)

The desktop shell uses Tauri 2 and packages the same web client used by Oqab AI Web. The app loads the local web assets; API requests are sent to the configured Oqab deployment.

## Requirements
- Node.js 20+
- Rust stable
- Tauri platform prerequisites (WebView2 on Windows; WebKitGTK and build tools on Linux)

## Build

```sh
cd apps/desktop
npm install
npm run tauri -- build
```

Artifacts are generated under `src-tauri/target/release/bundle`. Windows builds produce an installer; Linux builds produce the formats supported by the runner. This repository contains the buildable application shell, not precompiled installers.
