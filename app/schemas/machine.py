from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class MachineBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    line: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = Field("stopped", pattern="^(running|stopped|warning|critical|maintenance)$")
    oee_percentage: Optional[float] = Field(None, ge=0, le=100)
    anomaly_score: Optional[float] = Field(None, ge=0, le=1)
    last_maintenance_date: Optional[datetime] = None
    next_maintenance_date: Optional[datetime] = None
    maintenance_interval_days: Optional[int] = Field(None, ge=1, le=365)
    machine_type: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    serial_number: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = True
    auto_maintenance_enabled: Optional[bool] = False

class MachineCreate(MachineBase): 
    pass

class MachineUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    line: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    status: Optional[str] = Field(None, pattern="^(running|stopped|warning|critical|maintenance)$")
    oee_percentage: Optional[float] = Field(None, ge=0, le=100)
    anomaly_score: Optional[float] = Field(None, ge=0, le=1)
    last_maintenance_date: Optional[datetime] = None
    next_maintenance_date: Optional[datetime] = None
    maintenance_interval_days: Optional[int] = Field(None, ge=1, le=365)
    machine_type: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    serial_number: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None
    auto_maintenance_enabled: Optional[bool] = None

class MachineRead(MachineBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class MachineStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(running|stopped|warning|critical|maintenance)$")
    oee_percentage: Optional[float] = Field(None, ge=0, le=100)
    anomaly_score: Optional[float] = Field(None, ge=0, le=1)

class MachineMaintenanceUpdate(BaseModel):
    last_maintenance_date: Optional[datetime] = None
    next_maintenance_date: Optional[datetime] = None
    maintenance_interval_days: Optional[int] = Field(None, ge=1, le=365)
