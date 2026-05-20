from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, text, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))
    status = Column(String(32), nullable=False, server_default='open')  # open, in_progress, done, cancelled
    title = Column(String(255), nullable=False)
    description = Column(String(2048), nullable=True)
    machine_id = Column(UUID(as_uuid=True), ForeignKey('machines.id', ondelete='SET NULL'), nullable=True)
    alarm_id = Column(Integer, ForeignKey('alarms.id', ondelete='SET NULL'), nullable=True)
    assignee = Column(String(255), nullable=True)
    
    # Additional ticket fields
    ticket_type = Column(String(64), nullable=True)  # Maintenance, Repair, Inspection, etc.
    priority = Column(String(32), nullable=True)  # Low, Medium, High, Critical
    category = Column(String(64), nullable=True)  # Mechanical, Electrical, Software, etc.
    
    # Scheduling and timing
    scheduled_start = Column(DateTime(timezone=True), nullable=True)
    scheduled_end = Column(DateTime(timezone=True), nullable=True)
    actual_start = Column(DateTime(timezone=True), nullable=True)
    actual_end = Column(DateTime(timezone=True), nullable=True)
    estimated_duration_hours = Column(Float, nullable=True)
    actual_duration_hours = Column(Float, nullable=True)
    
    # Assignment and workflow
    created_by = Column(String(255), nullable=True)  # User who created the ticket
    assigned_by = Column(String(255), nullable=True)  # User who assigned the ticket
    assigned_at = Column(DateTime(timezone=True), nullable=True)
    completed_by = Column(String(255), nullable=True)  # User who completed the ticket
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Work details
    work_notes = Column(String(4096), nullable=True)  # Detailed work notes
    parts_used = Column(String(1024), nullable=True)  # List of parts used
    cost_estimate = Column(Float, nullable=True)  # Estimated cost
    actual_cost = Column(Float, nullable=True)  # Actual cost
    
    # Status tracking
    is_urgent = Column(Boolean, server_default=text('false'))
    requires_approval = Column(Boolean, server_default=text('false'))
    approved_by = Column(String(255), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Related information
    related_tickets = Column(String(512), nullable=True)  # Comma-separated list of related ticket IDs
    external_reference = Column(String(255), nullable=True)  # External system reference
