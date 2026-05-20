from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class MeasurementCreate(BaseModel):
    machine_id: UUID
    sensor_type: str
    value: float
    meta: Optional[Dict[str, Any]] = None

class MeasurementIn(BaseModel):
    time: Optional[datetime] = None
    machine_id: UUID
    sensor_type: str
    value: float
    meta: Optional[Dict[str, Any]] = None

class MeasurementRead(BaseModel):
    time: datetime
    machine_id: UUID
    sensor_type: str
    value: float
    meta: Optional[Dict[str, Any]] = None

    model_config = {"from_attributes": True}

class MeasurementOut(BaseModel):
    time: datetime
    machine_id: UUID
    sensor_type: str
    value: float
    meta: Optional[Dict[str, Any]] = None

    model_config = {"from_attributes": True}

class MeasurementQuery(BaseModel):
    machine_id: UUID
    sensor_type: str
    start: datetime
    end: datetime
    limit: int = 1000

class MeasurementBatch(BaseModel):
    measurements: list[MeasurementCreate]