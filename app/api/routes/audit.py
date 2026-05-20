from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app.models.audit import AuditLog
from app.schemas.audit import AuditLogRead, AuditLogCreate
from app.auth.login import require_roles
from app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["audit"])

@router.get("/", response_model=List[AuditLogRead])
def list_audit_logs(
    actor_email: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    resource: Optional[str] = Query(None),
    limit: int = Query(1000, ge=1, le=10000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin'))
):
    """Get audit logs with optional filtering"""
    audit_service = AuditService(db)
    return audit_service.get_audit_logs(
        actor_email=actor_email,
        action=action,
        resource=resource,
        limit=limit
    )

@router.get("/{audit_id}", response_model=AuditLogRead)
def get_audit_log(
    audit_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Get a specific audit log entry"""
    audit_log = db.get(AuditLog, audit_id)
    if not audit_log:
        raise HTTPException(status_code=404, detail="Audit log not found")
    return audit_log

@router.get("/user/{user_email}", response_model=List[AuditLogRead])
def get_user_audit_logs(
    user_email: str,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Get audit logs for a specific user"""
    audit_service = AuditService(db)
    return audit_service.get_audit_logs(
        actor_email=user_email,
        limit=limit
    )

@router.get("/actions/{action}", response_model=List[AuditLogRead])
def get_action_audit_logs(
    action: str,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Get audit logs for a specific action"""
    audit_service = AuditService(db)
    return audit_service.get_audit_logs(
        action=action,
        limit=limit
    )