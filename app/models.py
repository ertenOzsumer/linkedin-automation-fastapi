from pydantic import BaseModel, HttpUrl
from typing import Dict, List

class SessionPayload(BaseModel):
    """Payload to create a session: LinkedIn cookies and browser user-agent."""
    cookies: List[Dict]  # e.g., [{name, value, domain, path, secure, httpOnly}]
    user_agent: str

class ConnectPayload(BaseModel):
    """Payload to send a connection request."""
    session_id: str
    profile_url: HttpUrl

class MessagePayload(BaseModel):
    """Payload to send a message to an existing connection."""
    session_id: str
    profile_url: HttpUrl
    message: str
