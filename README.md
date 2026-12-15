# PixelForge

**Turn Pixels Into Production-Ready Code.**

PixelForge converts screenshots, mockups, and screen recordings into working front-end code using AI models you configure. It is a rebranded and hardened fork of [abi/screenshot-to-code](https://github.com/abi/screenshot-to-code) (MIT, see [NOTICE.md](NOTICE.md)); the proven generation pipeline is kept intact.

- React + Vite + Tailwind frontend (dark-first), FastAPI backend, streaming over WebSocket
- Stacks: HTML + Tailwind, HTML + CSS, React + Tailwind, Vue + Tailwind, Bootstrap, Ionic + Tailwind (Vue and Ionic are marked beta upstream)
- Input: screenshots (drag and drop, up to 5), screen recordings, URL screenshot (needs a ScreenshotOne key), text prompts, code import
- Editable code with syntax highlighting, copy/download/ZIP export, sandboxed live preview with desktop/mobile sizes, version history, follow-up edits

## AI providers and cost

PixelForge **does not include free AI**. You bring your own key; the provider bills you.

| Variable | Provider | Notes |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI | at least one of the three is required |
| `ANTHROPIC_API_KEY` | Anthropic | |
| `GEMINI_API_KEY` | Google Gemini | needed for asset extraction and video mode; Google AI Studio keys may have a free tier with rate limits, check Google's current terms |
| `REPLICATE_API_KEY` | Replicate | optional: image generation/editing (env only) |

Keys can live in `backend/.env` (or host environment variables), or be pasted into **Settings** in the app. Keys pasted in Settings are kept in your browser's localStorage and sent to your own backend per request; they are never in the frontend bundle. For a public deployment, prefer server-side env vars and set `CORS_ORIGINS`.

Local models: any OpenAI-compatible server (e.g. Ollama at `http://localhost:11434/v1`) can be targeted with `OPENAI_BASE_URL` when `IS_PROD=false`. Upstream reports poor quality with open models; this has not been verified in PixelForge.

## Quick start (local)

Requires Python 3.10+, [Poetry](https://python-poetry.org), Node 20+, and [pnpm](https://pnpm.io).

```bash
# Backend
cd backend
cp .env.example .env        # add at least one provider key
poetry install
poetry run playwright install chromium   # optional: enables screenshot preview tool
poetry run uvicorn main:app --reload --port 7001 --ws-max-size 104857600

# Frontend (new terminal)
cd frontend
pnpm install
pnpm dev
```

Open http://localhost:5173. In dev, the Vite proxy forwards to the backend on port 7001, so no frontend env is needed.

Tests: `cd backend && poetry run pytest` and `cd frontend && pnpm test`. Build: `cd frontend && pnpm build`.

## Environment variables

### Backend (`backend/.env.example`)

Locally these go in `backend/.env`; on Railway they are service variables. **API keys exist only here.**

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` | one of them | none | AI providers (billed by the provider). Gemini is also needed for asset extraction and video mode |
| `REPLICATE_API_KEY` | no | none | Image generation/editing |
| `CORS_ORIGINS` | **production** | localhost:5173 | Comma-separated allowed browser origins, applied to both CORS and the WebSocket handshake. `*` inside a host is a subdomain wildcard, e.g. `https://pixelforge.pages.dev,https://*.pixelforge.pages.dev` |
| `IS_PROD` | **production** | `false` | Set `true` when public. Ignores a client-supplied OpenAI base URL and warns if `CORS_ORIGINS` is still localhost-only |
| `PORT` | set by Railway | 7001 | Port the container listens on (the Docker image honours it) |
| `RAILWAY_PUBLIC_DOMAIN` | set by Railway | none | Used automatically as the public base URL for saved assets |
| `LOCAL_ASSET_BASE_URL` | non-Railway hosts | loopback / Railway domain | Public URL of the backend, if not on Railway |
| `LOCAL_ASSET_DIR` | no | `backend/local_assets` | Saved-asset storage. Railway's disk is ephemeral; attach a Volume and point this at it to keep assets across deploys |
| `OPENAI_BASE_URL` | no | none | OpenAI-compatible endpoint (ignored when `IS_PROD=true`) |
| `ENABLE_DEV_ROUTES` | no | `false` | Upstream eval/log routes. Never enable on a public server |
| `MAX_IMAGE_BYTES`, `MAX_VIDEO_BYTES`, `MAX_INPUT_FILES` | no | 20 MB, 20 MB, 5 | Server-side upload limits |

### Frontend (`frontend/.env.example`)

Public values baked into the bundle at build time. **Never put keys here.**

| Variable | Required | Purpose |
|---|---|---|
| `VITE_HTTP_BACKEND_URL` | **production** | `https://<backend-domain>` |
| `VITE_WS_BACKEND_URL` | no | `wss://<backend-domain>`; derived from the HTTP URL when omitted. An insecure `ws://` on an HTTPS page is upgraded to `wss://` automatically |

Locally, leave both unset: the Vite dev server proxies to the backend on port 7001. A production build with neither set shows a red "no backend configured" banner instead of failing silently.

## Deployment

Order matters because each side needs the other's URL: deploy the backend first, then the frontend, then come back and finalize `CORS_ORIGINS`.

### 1. Push to GitHub

```bash
git init && git add . && git commit -m "PixelForge"
git branch -M main
git remote add origin https://github.com/<you>/pixelforge.git
git push -u origin main
```

Check `git status` first: no `.env` file should be staged (`.gitignore` excludes them). The included GitHub Actions workflow runs the backend tests and frontend tests and build on every push.

### 2. Backend on Railway

1. Railway: **New Project, Deploy from GitHub repo**, pick the repo.
2. Service **Settings, Root Directory: `backend`**. Railway reads `backend/railway.json` and builds `backend/Dockerfile`. It starts uvicorn on Railway's `$PORT` with proxy headers enabled and a 100 MB WebSocket limit, with `/health` as the health check.
3. **Variables:** add at least one provider key, `IS_PROD=true`, and a temporary `CORS_ORIGINS=http://localhost:5173`.
4. **Settings, Networking, Generate Domain.** Open `https://<domain>/health`; it should return `{"status":"ok"}`.

The image installs Chromium for the optional screenshot-preview tool. To make builds smaller and faster, set the build argument `SKIP_CHROMIUM=1`; the app skips that tool when Chromium is missing.

### 3. Frontend on Cloudflare Pages

1. Cloudflare: **Workers & Pages, Create, Pages, Connect to Git**, pick the repo.
2. **Root directory** `frontend`, **build command** `pnpm build`, **output directory** `dist`. Node 22 is pinned by `frontend/.node-version`.
3. **Variables (build):** `VITE_HTTP_BACKEND_URL=https://<railway-domain>` and optionally `VITE_WS_BACKEND_URL=wss://<railway-domain>`.
4. Deploy. `public/_redirects` provides single-page-app routing and `public/_headers` adds basic security headers.

### 4. Finalize CORS

Back in Railway, set `CORS_ORIGINS=https://<project>.pages.dev,https://*.<project>.pages.dev` (the second entry covers preview deployments; add your custom domain if you use one) and redeploy. Then open the Pages URL, go to Settings, and confirm the "Server providers" panel shows your configured provider.

### Troubleshooting

| Symptom | Likely cause |
|---|---|
| Red "no backend configured" banner | `VITE_HTTP_BACKEND_URL` was not set at build time. Set it and redeploy |
| Settings says it can't reach the backend | Wrong URL, backend down, or the Pages domain is missing from `CORS_ORIGINS` |
| Generation fails immediately with a WebSocket error | Origin not allowed in `CORS_ORIGINS` (the backend log says "Rejected WebSocket from disallowed origin") |
| "No ... API key found" | No provider key on the backend and none pasted in Settings |
| Saved assets disappear after redeploy | Railway disk is ephemeral; attach a Volume and set `LOCAL_ASSET_DIR` |

Because the backend spends your provider credits, anyone who can reach it from an allowed origin can generate. Keep `CORS_ORIGINS` tight, set spend limits at your provider, and consider leaving server keys unset so each user supplies their own in Settings (kept in their browser, sent per request over TLS).

### Docker (local)

`docker compose up --build` after creating `backend/.env`; app on http://localhost:5173.

## Security notes

- Upload type, content (magic bytes), size and count validated server-side
- Preview renders generated code in a sandboxed iframe
- WebSocket and CORS restricted to `CORS_ORIGINS` (wildcards are anchored, so lookalike domains do not match)
- Provider keys are read by the backend only; the frontend bundle contains none
- No analytics or third-party telemetry
- Never commit `.env` files; `.gitignore` excludes them

## License

MIT. Original work Copyright (c) 2023 Abi Raja; modifications by PixelForge contributors. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
