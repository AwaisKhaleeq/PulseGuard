from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.audit import AuditLog
from app.schemas.audit import AuditLogCreate

class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def log_action(
        self,
        actor_email: Optional[str],
        action: str,
        resource: str,
        before: Optional[Dict[str, Any]] = None,
        after: Optional[Dict[str, Any]] = None
    ) -> AuditLog:
        """Log an action to the audit log"""
        audit_entry = AuditLog(
            actor_email=actor_email,
            action=action,
            resource=resource,
            before=before,
            after=after
        )
        self.db.add(audit_entry)
        self.db.commit()
        self.db.refresh(audit_entry)
        return audit_entry

    def log_user_action(
        self,
        actor_email: str,
        action: str,
        resource: str,
        resource_id: str,
        before: Optional[Dict[str, Any]] = None,
        after: Optional[Dict[str, Any]] = None
    ) -> AuditLog:
        """Log a user action with resource ID"""
        return self.log_action(
            actor_email=actor_email,
            action=action,
            resource=f"{resource}:{resource_id}",
            before=before,
            after=after
        )

    def log_login(self, user_email: str) -> AuditLog:
        """Log user login"""
        return self.log_action(
            actor_email=user_email,
            action="login",
            resource="user_session"
        )

    def log_logout(self, user_email: str) -> AuditLog:
        """Log user logout"""
        return self.log_action(
            actor_email=user_email,
            action="logout",
            resource="user_session"
        )

    def log_create(self, actor_email: str, resource: str, resource_id: str, data: Dict[str, Any]) -> AuditLog:
        """Log resource creation"""
        return self.log_user_action(
            actor_email=actor_email,
            action="create",
            resource=resource,
            resource_id=resource_id,
            after=data
        )

    def log_update(self, actor_email: str, resource: str, resource_id: str, before: Dict[str, Any], after: Dict[str, Any]) -> AuditLog:
        """Log resource update"""
        return self.log_user_action(
            actor_email=actor_email,
            action="update",
            resource=resource,
            resource_id=resource_id,
            before=before,
            after=after
        )

    def log_delete(self, actor_email: str, resource: str, resource_id: str, data: Dict[str, Any]) -> AuditLog:
        """Log resource deletion"""
        return self.log_user_action(
            actor_email=actor_email,
            action="delete",
            resource=resource,
            resource_id=resource_id,
            before=data
        )

    def log_alarm_acknowledge(self, actor_email: str, alarm_id: int) -> AuditLog:
        """Log alarm acknowledgment"""
        return self.log_user_action(
            actor_email=actor_email,
            action="acknowledge",
            resource="alarm",
            resource_id=str(alarm_id)
        )

    def log_alarm_clear(self, actor_email: str, alarm_id: int) -> AuditLog:
        """Log alarm clearing"""
        return self.log_user_action(
            actor_email=actor_email,
            action="clear",
            resource="alarm",
            resource_id=str(alarm_id)
        )

    def get_audit_logs(
        self,
        actor_email: Optional[str] = None,
        action: Optional[str] = None,
        resource: Optional[str] = None,
        limit: int = 1000
    ) -> list[AuditLog]:
        """Get audit logs with optional filtering"""
        query = self.db.query(AuditLog)
        
        if actor_email:
            query = query.filter(AuditLog.actor_email == actor_email)
        
        if action:
            query = query.filter(AuditLog.action == action)
        
        if resource:
            query = query.filter(AuditLog.resource.like(f"%{resource}%"))
        
        return query.order_by(AuditLog.created_at.desc()).limit(limit).all()