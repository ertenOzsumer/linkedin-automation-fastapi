import time, secrets

class SessionStore:
    """Very simple in-memory session store with TTL.

    For production, replace with Redis and encryption-at-rest.

    Cookies are kept in memory only and never logged.
    """
    def __init__(self, ttl_seconds: int = 3600):
        self.ttl = ttl_seconds
        self._mem = {}  # sid -> {cookies, ua, exp}

    def create(self, cookies, ua) -> str:
        """Create a new session and return a random session_id."""
        sid = f"sess_{secrets.token_hex(8)}"
        self._mem[sid] = {"cookies": cookies, "ua": ua, "exp": time.time() + self.ttl}
        return sid

    def get(self, sid: str):
        """Get session if exists and not expired."""
        data = self._mem.get(sid)
        if not data:
            return None
        if data["exp"] < time.time():
            del self._mem[sid]
            return None
        return data

    def exists(self, sid: str) -> bool:
        """Return True if session is valid."""
        return self.get(sid) is not None

    def revoke(self, sid: str):
        """Remove a session immediately."""
        self._mem.pop(sid, None)
