from fastapi import FastAPI, HTTPException
from app.session_store import SessionStore
from app.models import SessionPayload, ConnectPayload, MessagePayload
from app.selenium_client import SeleniumClient

app = FastAPI(title="LinkedIn Automation API")

# In-memory session store with TTL (seconds). For production, switch to Redis.
store = SessionStore(ttl_seconds=3600)

@app.get("/health")
def health():
    """Simple health endpoint."""
    return {"ok": True}

@app.post("/session")
def create_session(payload: SessionPayload):
    """Accept cookies and user-agent, validate login state, and return session_id."""
    sid = store.create(payload.cookies, payload.user_agent)
    ok = SeleniumClient.validate_session(sid, store)
    if not ok:
        store.revoke(sid)
        raise HTTPException(status_code=400, detail={"code": "INVALID_SESSION"})
    return {"ok": True, "session_id": sid}

@app.get("/session/{sid}/status")
def status(sid: str):
    """Check if session exists and is not expired."""
    return {"ok": store.exists(sid)}

@app.post("/session/{sid}/revoke")
def revoke(sid: str):
    """Forget and revoke a session immediately."""
    store.revoke(sid)
    return {"ok": True}

@app.post("/connect")
def connect(p: ConnectPayload):
    """Send a connection request (no note)."""
    if not store.exists(p.session_id):
        raise HTTPException(status_code=401, detail={"code": "INVALID_SESSION"})
    res = SeleniumClient.connect(p.session_id, store, p.profile_url)
    return res

@app.post("/message")
def message(p: MessagePayload):
    """Send a LinkedIn message to an existing connection."""
    if not store.exists(p.session_id):
        raise HTTPException(status_code=401, detail={"code": "INVALID_SESSION"})
    res = SeleniumClient.message(p.session_id, store, p.profile_url, p.message)
    return res
