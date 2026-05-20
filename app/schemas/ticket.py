from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class TicketBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2048)
    machine_id: Optional[UUID] = None
    alarm_id: Optional[int] = None
    assignee: Optional[str] = Field(None, max_length=255)
    status: str = Field("open", pattern="^(open|in_progress|done|cancelled)$")
    ticket_type: Optional[str] = Field(None, max_length=64)
    priority: Optional[str] = Field(None, pattern="^(Low|Medium|High|Critical)$")
    category: Optional[str] = Field(None, max_length=64)
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    estimated_duration_hours: Optional[float] = Field(None, ge=0)
    created_by: Optional[str] = Field(None, max_length=255)
    work_notes: Optional[str] = Field(None, max_length=4096)
    parts_used: Optional[str] = Field(None, max_length=1024)
    cost_estimate: Optional[float] = Field(None, ge=0)
    is_urgent: Optional[bool] = False
    requires_approval: Optional[bool] = False
    external_reference: Optional[str] = Field(None, max_length=255)

class TicketCreate(TicketBase): 
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2048)
    machine_id: Optional[UUID] = None
    alarm_id: Optional[int] = None
    assignee: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = Field(None, pattern="^(open|in_progress|done|cancelled)$")
    ticket_type: Optional[str] = Field(None, max_length=64)
    priority: Optional[str] = Field(None, pattern="^(Low|Medium|High|Critical)$")
    category: Optional[str] = Field(None, max_length=64)
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    estimated_duration_hours: Optional[float] = Field(None, ge=0)
    actual_duration_hours: Optional[float] = Field(None, ge=0)
    assigned_by: Optional[str] = Field(None, max_length=255)
    completed_by: Optional[str] = Field(None, max_length=255)
    work_notes: Optional[str] = Field(None, max_length=4096)
    parts_used: Optional[str] = Field(None, max_length=1024)
    cost_estimate: Optional[float] = Field(None, ge=0)
    actual_cost: Optional[float] = Field(None, ge=0)
    is_urgent: Optional[bool] = None
    requires_approval: Optional[bool] = None
    approved_by: Optional[str] = Field(None, max_length=255)
    external_reference: Optional[str] = Field(None, max_length=255)

class TicketRead(TicketBase):
    id: int
    created_at: datetime
    updated_at: datetime
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    actual_duration_hours: Optional[float] = None
    assigned_by: Optional[str] = None
    assigned_at: Optional[datetime] = None
    completed_by: Optional[str] = None
    completed_at: Optional[datetime] = None
    actual_cost: Optional[float] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    related_tickets: Optional[str] = None

    model_config = {"from_attributes": True}

class TicketAssignRequest(BaseModel):
    assignee: str = Field(..., min_length=1, max_length=255)
    assigned_by: str = Field(..., min_length=1, max_length=255)
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None

class TicketCompleteRequest(BaseModel):
    completed_by: str = Field(..., min_length=1, max_length=255)
    work_notes: Optional[str] = Field(None, max_length=4096)
    parts_used: Optional[str] = Field(None, max_length=1024)
    actual_cost: Optional[float] = Field(None, ge=0)
    actual_duration_hours: Optional[float] = Field(None, ge=0)
