from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List
from app.db import get_db
from app.models.machine import Machine
from app.schemas.machine import MachineCreate, MachineRead, MachineUpdate
from app.auth.login import require_roles

router = APIRouter(prefix="/machines", tags=["machines"])

@router.post("/", response_model=MachineRead)
def create_machine(
    payload: MachineCreate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    # Check if machine name already exists
    existing_machine = db.query(Machine).filter(Machine.name == payload.name).first()
    if existing_machine:
        raise HTTPException(status_code=400, detail="Machine with this name already exists")
    
    machine = Machine(**payload.model_dump())
    db.add(machine)
    db.commit()
    db.refresh(machine)
    return machine

@router.get("/", response_model=List[MachineRead])
def list_machines(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    return db.query(Machine).offset(skip).limit(limit).all()

@router.get("/{machine_id}", response_model=MachineRead)
def get_machine(
    machine_id: UUID, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    machine = db.get(Machine, machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine

@router.put("/{machine_id}", response_model=MachineRead)
def update_machine(
    machine_id: UUID,
    payload: MachineUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator'))
):
    machine = db.get(Machine, machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    
    # Check if new name conflicts with existing machine
    if payload.name and payload.name != machine.name:
        existing_machine = db.query(Machine).filter(Machine.name == payload.name).first()
        if existing_machine:
            raise HTTPException(status_code=400, detail="Machine with this name already exists")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(machine, field, value)
    
    db.commit()
    db.refresh(machine)
    return machine

@router.delete("/{machine_id}")
def delete_machine(
    machine_id: UUID, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin'))
):
    machine = db.get(Machine, machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    
    db.delete(machine)
    db.commit()
    return {"message": "Machine deleted successfully"}
