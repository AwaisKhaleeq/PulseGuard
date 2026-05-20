from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class AuditLogCreate(BaseModel):
    actor_email: Optional[str] = None
    action: str
    resource: str
    before: Optional[Dict[str, Any]] = None
    after: Optional[Dict[str, Any]] = None

class AuditLogRead(BaseModel):
    id: int
    created_at: datetime
    actor_email: Optional[str] = None
    action: str
    resource: str
    before: Optional[Dict[str, Any]] = None
    after: Optional[Dict[str, Any]] = None

    model_config = {"from_attributes": True}

