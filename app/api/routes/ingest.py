from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime, timedelta
from uuid import UUID
from typing import List, Optional
from app.db import get_db
from app.models.timeseries import Measurement
from app.models.machine import Machine
from app.models.sensor import Sensor
from app.schemas.timeseries import (
    MeasurementIn, MeasurementOut, MeasurementQuery, 
    MeasurementCreate, MeasurementRead, MeasurementBatch
)
from app.auth.login import require_roles
from app.services.alarm_service import evaluate_thresholds

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/measurement", response_model=MeasurementOut)
def ingest_measurement(
    payload: MeasurementIn, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    # Verify machine exists
    machine = db.get(Machine, payload.machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    
    # Verify sensor exists for this machine
    sensor = db.query(Sensor).filter(
        Sensor.machine_id == payload.machine_id,
        Sensor.sensor_type == payload.sensor_type
    ).first()
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found for this machine")
    
    t = payload.time or datetime.utcnow()
    row = Measurement(
        time=t, 
        machine_id=payload.machine_id, 
        sensor_type=payload.sensor_type, 
        value=payload.value, 
        meta=payload.meta
    )
    db.add(row)
    db.commit()
    
    # evaluate thresholds -> possible alarm
    evaluate_thresholds(db, payload.machine_id, payload.sensor_type, payload.value)
    
    db.refresh(row)
    return row

@router.post("/batch", response_model=List[MeasurementOut])
def ingest_measurements_batch(
    payload: MeasurementBatch,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator'))
):
    measurements = []
    
    for measurement_data in payload.measurements:
        # Verify machine exists
        machine = db.get(Machine, measurement_data.machine_id)
        if not machine:
            raise HTTPException(status_code=404, detail=f"Machine not found: {measurement_data.machine_id}")
        
        # Verify sensor exists for this machine
        sensor = db.query(Sensor).filter(
            Sensor.machine_id == measurement_data.machine_id,
            Sensor.sensor_type == measurement_data.sensor_type
        ).first()
        if not sensor:
            raise HTTPException(status_code=404, detail=f"Sensor not found for machine {measurement_data.machine_id}")
        
        measurement = Measurement(**measurement_data.model_dump())
        db.add(measurement)
        measurements.append(measurement)
        
        # Check for alarm conditions
        evaluate_thresholds(db, measurement_data.machine_id, measurement_data.sensor_type, measurement_data.value)
    
    db.commit()
    for measurement in measurements:
        db.refresh(measurement)
    
    return measurements

@router.post("/query", response_model=List[MeasurementOut])
def query_measurements(
    q: MeasurementQuery, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    res = db.query(Measurement).filter(
        Measurement.machine_id == q.machine_id,
        Measurement.sensor_type == q.sensor_type,
        Measurement.time.between(q.start, q.end)
    ).order_by(Measurement.time.asc()).limit(q.limit).all()
    return res

@router.get("/latest", response_model=List[MeasurementOut])
def get_latest_measurements(
    machine_id: Optional[UUID] = Query(None),
    sensor_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    # Get the latest measurement for each sensor
    subquery = db.query(
        Measurement.machine_id,
        Measurement.sensor_type,
        db.func.max(Measurement.time).label('latest_time')
    ).group_by(Measurement.machine_id, Measurement.sensor_type).subquery()
    
    query = db.query(Measurement).join(
        subquery,
        and_(
            Measurement.machine_id == subquery.c.machine_id,
            Measurement.sensor_type == subquery.c.sensor_type,
            Measurement.time == subquery.c.latest_time
        )
    )
    
    if machine_id:
        query = query.filter(Measurement.machine_id == machine_id)
    
    if sensor_type:
        query = query.filter(Measurement.sensor_type == sensor_type)
    
    return query.all()
