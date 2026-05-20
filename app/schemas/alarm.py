from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class AlarmBase(BaseModel):
    machine_id: Optional[UUID] = None
    sensor_type: Optional[str] = Field(None, max_length=64)
    severity: str = Field("Medium")
    message: str = Field(..., min_length=1, max_length=1024)
    equipment_name: Optional[str] = Field(None, max_length=255)
    source: Optional[str] = Field(None, max_length=64)
    threshold_value: Optional[float] = None
    actual_value: Optional[float] = None
    category: Optional[str] = Field(None, max_length=64)
    subcategory: Optional[str] = Field(None, max_length=64)
    priority: Optional[int] = Field(3, ge=1, le=4)
    escalation_level: Optional[int] = Field(0, ge=0)
    related_ticket_id: Optional[int] = None
    related_measurement_id: Optional[str] = Field(None, max_length=255)

class AlarmCreate(AlarmBase):
    pass

class AlarmUpdate(BaseModel):
    acknowledged: Optional[bool] = None
    cleared: Optional[bool] = None
    acknowledged_by: Optional[str] = Field(None, max_length=255)
    cleared_by: Optional[str] = Field(None, max_length=255)
    severity: Optional[str] = Field(None)
    message: Optional[str] = Field(None, min_length=1, max_length=1024)
    priority: Optional[int] = Field(None, ge=1, le=4)
    escalation_level: Optional[int] = Field(None, ge=0)

class AlarmRead(AlarmBase):
    id: int
    created_at: datetime
    updated_at: datetime
    acknowledged: bool = False
    cleared: bool = False
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    cleared_by: Optional[str] = None
    cleared_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class AlarmAcknowledgeRequest(BaseModel):
    acknowledged_by: str = Field(..., min_length=1, max_length=255)

class AlarmClearRequest(BaseModel):
    cleared_by: str = Field(..., min_length=1, max_length=255)

class AlarmBulkAcknowledgeRequest(BaseModel):
    alarm_ids: list[int] = Field(..., min_items=1)
    acknowledged_by: str = Field(..., min_length=1, max_length=255)
