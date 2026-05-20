from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from uuid import UUID
from typing import List, Optional
from datetime import datetime
from app.db import get_db
from app.models.ticket import Ticket
from app.models.machine import Machine
from app.models.alarm import Alarm
from app.schemas.ticket import TicketCreate, TicketRead, TicketUpdate
from app.auth.login import require_roles

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("/", response_model=TicketRead)
def create_ticket(
    payload: TicketCreate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    # Verify machine exists if provided
    if payload.machine_id:
        machine = db.get(Machine, payload.machine_id)
        if not machine:
            raise HTTPException(status_code=404, detail="Machine not found")
    
    # Verify alarm exists if provided
    if payload.alarm_id:
        alarm = db.get(Alarm, payload.alarm_id)
        if not alarm:
            raise HTTPException(status_code=404, detail="Alarm not found")
    
    ticket = Ticket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

@router.get("/", response_model=List[TicketRead])
def list_tickets(
    machine_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    assignee: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    query = db.query(Ticket)
    
    if machine_id:
        query = query.filter(Ticket.machine_id == machine_id)
    
    if status:
        query = query.filter(Ticket.status == status)
    
    if assignee:
        query = query.filter(Ticket.assignee == assignee)
    
    return query.order_by(desc(Ticket.created_at)).offset(skip).limit(limit).all()

@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.put("/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int, 
    payload: TicketUpdate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator'))
):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Verify machine exists if being updated
    if payload.machine_id:
        machine = db.get(Machine, payload.machine_id)
        if not machine:
            raise HTTPException(status_code=404, detail="Machine not found")
    
    # Verify alarm exists if being updated
    if payload.alarm_id:
        alarm = db.get(Alarm, payload.alarm_id)
        if not alarm:
            raise HTTPException(status_code=404, detail="Alarm not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    ticket.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket

@router.delete("/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    db.delete(ticket)
    db.commit()
    return {"message": "Ticket deleted successfully"}

@router.get("/statistics/summary")
def get_ticket_statistics(
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    """Get ticket statistics"""
    total_tickets = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "open").count()
    in_progress_tickets = db.query(Ticket).filter(Ticket.status == "in_progress").count()
    done_tickets = db.query(Ticket).filter(Ticket.status == "done").count()
    
    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "done_tickets": done_tickets
    }
