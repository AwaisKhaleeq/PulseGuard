from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from app.db import get_db
from app.models.sensor import Sensor
from app.models.machine import Machine
from app.schemas.sensor import SensorCreate, SensorRead, SensorUpdate
from app.auth.login import require_roles

router = APIRouter(prefix="/sensors", tags=["sensors"])

@router.post("/", response_model=SensorRead)
def create_sensor(
    payload: SensorCreate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    # Verify machine exists
    machine = db.get(Machine, payload.machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    
    # Check if sensor type already exists for this machine
    existing_sensor = db.query(Sensor).filter(
        Sensor.machine_id == payload.machine_id,
        Sensor.sensor_type == payload.sensor_type
    ).first()
    if existing_sensor:
        raise HTTPException(status_code=400, detail="Sensor type already exists for this machine")
    
    sensor = Sensor(**payload.model_dump())
    db.add(sensor)
    db.commit()
    db.refresh(sensor)
    return sensor

@router.get("/", response_model=List[SensorRead])
def list_sensors(
    machine_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    query = db.query(Sensor)
    if machine_id:
        query = query.filter(Sensor.machine_id == machine_id)
    return query.offset(skip).limit(limit).all()

@router.get("/{sensor_id}", response_model=SensorRead)
def get_sensor(
    sensor_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    sensor = db.get(Sensor, sensor_id)
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor

@router.put("/{sensor_id}", response_model=SensorRead)
def update_sensor(
    sensor_id: UUID,
    payload: SensorUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator'))
):
    sensor = db.get(Sensor, sensor_id)
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sensor, field, value)
    
    db.commit()
    db.refresh(sensor)
    return sensor

@router.delete("/{sensor_id}")
def delete_sensor(
    sensor_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    sensor = db.get(Sensor, sensor_id)
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    
    db.delete(sensor)
    db.commit()
    return {"message": "Sensor deleted successfully"}
