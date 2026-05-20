from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class SensorBase(BaseModel):
    machine_id: UUID
    sensor_type: str
    unit: Optional[str] = None
    min_threshold: Optional[float] = None
    max_threshold: Optional[float] = None

class SensorCreate(SensorBase): 
    pass

class SensorUpdate(BaseModel):
    unit: Optional[str] = None
    min_threshold: Optional[float] = None
    max_threshold: Optional[float] = None

class SensorRead(SensorBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
