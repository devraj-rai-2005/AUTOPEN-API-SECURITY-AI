# backend/schemas/events.py
from typing import Any, Dict, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class AgentEvent(BaseModel):
    event_type: str = Field(..., description="LOG, RECON, EXPLOIT, CRITIC, REMEDIATION, COMPLETED, ERROR")
    agent_name: str
    scan_id: str
    endpoint: Optional[str] = None
    message: str
    payload: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))