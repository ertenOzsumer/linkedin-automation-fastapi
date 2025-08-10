# LinkedIn Messaging Automation — FastAPI + Selenium + Chrome Extension (MV3)

**Dockerized FastAPI** service that uses **Selenium (headless Chrome)** to send LinkedIn connection requests and messages.
Authentication uses **LinkedIn cookies + user-agent** captured by a **Chrome extension** (no credentials, no 2FA).
Includes a minimal HTML/JS page to drive the flow.

> ⚠️ **Important:** Automating LinkedIn may violate LinkedIn's Terms of Service and can lead to account restrictions. Use at your own risk, preferably on test accounts and with low volumes.

## Features
- **API endpoints**: `/session`, `/connect`, `/message`, `/session/{id}/status`, `/session/{id}/revoke`, `/health`
- **Authentication without credentials**: cookies (e.g., `li_at`) + browser user-agent
- **Security**: cookies are never logged; in-memory store with TTL; optional Redis can be added
- **Resilience**: smart waits, retries, light random delays; structured error mapping
- **Chrome Extension (MV3)**: collects cookies + UA on `*.linkedin.com` and sends to the server
- **Simple control page**: plain HTML/JS to call `connect`/`message` with a `session_id`
- **Docker-ready**: `Dockerfile` and `docker-compose.yml`

## Endpoints (summary)
- `POST /session` → `{ cookies: Cookie[], user_agent: string }` → validates login state → `{session_id}`
- `GET /session/{id}/status` → `{ ok: boolean }`
- `POST /session/{id}/revoke` → revoke and forget session
- `POST /connect` → `{ session_id, profile_url }` → sends connection request (no note)
- `POST /message` → `{ session_id, profile_url, message }` → sends message (requires connection)
- `GET /health` → health check

**Errors** are mapped to codes like: `NOT_CONNECTED`, `RATE_LIMITED`, `INVALID_SESSION`, `PROFILE_NOT_FOUND`, `UI_CHANGED`.

## Quickstart (Docker)
```bash
# 1) Build & run API
docker compose up --build

# 2) Load the Chrome extension (unpacked)
#   - Go to chrome://extensions
#   - Toggle "Developer mode"
#   - Click "Load unpacked" and select the ./extension folder

# 3) Use the extension popup on LinkedIn to collect cookies & user-agent.
#    It will POST to http(s)://<YOUR_HOST>:8000/session and show the returned session_id.

# 4) Open the simple control page (./web/index.html) in a browser.
#    Paste the session_id, enter a LinkedIn profile URL, choose "connect" or "message".
```

## Local Dev (without Docker)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Environment
- Default in-memory store with TTL (configurable in `app/session_store.py`)
- For production, consider Redis and HTTPS termination

## Notes
- UI selectors for LinkedIn are **fragile** and may need updates over time
- Use small randomized delays; avoid high-frequency actions

## Demo Flow (expected)
1. `/session`: validate authenticated state from cookies → returns `session_id`
2. `/connect`: visits profile, clicks **Connect → Send**; returns `{ ok: true, url, ts }`
3. `/message`: visits profile, clicks **Message**, types and sends; returns success or `NOT_CONNECTED`
