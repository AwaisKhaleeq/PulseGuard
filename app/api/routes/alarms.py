from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from uuid import UUID
from typing import List, Optional
from datetime import datetime, timedelta
from app.db import get_db
from app.models.alarm import Alarm
from app.models.user import User
from app.schemas.alarm import AlarmCreate, AlarmRead, AlarmUpdate
from app.auth.login import require_roles, get_current_user
from app.services.alarm_service import AlarmService

router = APIRouter(prefix="/alarms", tags=["alarms"])

@router.get("/", response_model=List[AlarmRead])
def list_alarms(
    machine_id: Optional[UUID] = Query(None),
    severity: Optional[str] = Query(None),
    acknowledged: Optional[bool] = Query(None),
    cleared: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(500, ge=1, le=1000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    query = db.query(Alarm)
    
    if machine_id:
        query = query.filter(Alarm.machine_id == machine_id)
    
    if severity:
        query = query.filter(Alarm.severity == severity)
    
    if acknowledged is not None:
        query = query.filter(Alarm.acknowledged == acknowledged)
    
    if cleared is not None:
        query = query.filter(Alarm.cleared == cleared)
    
    return query.order_by(desc(Alarm.created_at)).offset(skip).limit(limit).all()

@router.get("/active", response_model=List[AlarmRead])
def get_active_alarms(
    machine_id: Optional[UUID] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    """Get all active (non-cleared) alarms"""
    alarm_service = AlarmService(db)
    return alarm_service.get_active_alarms(machine_id)

@router.get("/statistics")
def get_alarm_statistics(
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    """Get alarm statistics"""
    alarm_service = AlarmService(db)
    return alarm_service.get_alarm_statistics()

@router.get("/{alarm_id}", response_model=AlarmRead)
def get_alarm(
    alarm_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    alarm = db.get(Alarm, alarm_id)
    if not alarm:
        raise HTTPException(status_code=404, detail="Alarm not found")
    return alarm

@router.post("/", response_model=AlarmRead)
def create_alarm(
    payload: AlarmCreate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    alarm = Alarm(**payload.model_dump())
    db.add(alarm)
    db.commit()
    db.refresh(alarm)
    return alarm

@router.put("/{alarm_id}", response_model=AlarmRead)
def update_alarm(
    alarm_id: int,
    payload: AlarmUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator'))
):
    alarm = db.get(Alarm, alarm_id)
    if not alarm:
        raise HTTPException(status_code=404, detail="Alarm not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(alarm, field, value)
    
    alarm.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(alarm)
    return alarm

@router.post("/{alarm_id}/acknowledge")
def acknowledge_alarm(
    alarm_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_roles('admin','operator'))
):
    alarm_service = AlarmService(db)
    success = alarm_service.acknowledge_alarm(alarm_id, current_user.email)
    if not success:
        raise HTTPException(status_code=404, detail="Alarm not found")
    return {"message": "Alarm acknowledged successfully"}

@router.post("/bulk_acknowledge")
def bulk_acknowledge_alarms(
    alarm_ids: List[int],
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles('admin','operator'))
):
    alarm_service = AlarmService(db)
    count = alarm_service.bulk_acknowledge_alarms(alarm_ids, current_user.email)
    return {"message": f"{count} alarms acknowledged successfully"}

@router.post("/{alarm_id}/clear")
def clear_alarm(
    alarm_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_roles('admin'))
):
    alarm_service = AlarmService(db)
    success = alarm_service.clear_alarm(alarm_id, current_user.email)
    if not success:
        raise HTTPException(status_code=404, detail="Alarm not found")
    return {"message": "Alarm cleared successfully"}

# Legacy endpoints for backward compatibility
@router.post("/{alarm_id}/ack")
def ack_alarm_legacy(
    alarm_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_roles('admin','operator'))
):
    """Legacy endpoint for acknowledging alarms"""
    return acknowledge_alarm(alarm_id, db, current_user)
