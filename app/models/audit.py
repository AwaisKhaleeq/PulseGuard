from sqlalchemy import Column, Integer, String, DateTime, text
from sqlalchemy.dialects.postgresql import JSONB
from app.models.base import Base

class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    actor_email = Column(String(255), nullable=True)
    action = Column(String(255), nullable=False)
    resource = Column(String(255), nullable=False)
    before = Column(JSONB, nullable=True)
    after = Column(JSONB, nullable=True)
