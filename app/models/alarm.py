from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, text, Float
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class Alarm(Base):
    __tablename__ = "alarms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))
    machine_id = Column(UUID(as_uuid=True), ForeignKey('machines.id', ondelete='SET NULL'), nullable=True)
    sensor_type = Column(String(64), nullable=True)
    severity = Column(String(32), nullable=False)  # Kritisch, Hoch, Medium, Niedrig
    message = Column(String(1024), nullable=False)
    acknowledged = Column(Boolean, server_default=text('false'))
    cleared = Column(Boolean, server_default=text('false'))
    
    # Additional alarm fields
    equipment_name = Column(String(255), nullable=True)  # Equipment name for display
    source = Column(String(64), nullable=True)  # Sensor, Modell, Regel
    threshold_value = Column(Float, nullable=True)  # Threshold that was breached
    actual_value = Column(Float, nullable=True)  # Actual value that triggered alarm
    acknowledged_by = Column(String(255), nullable=True)  # User who acknowledged
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    cleared_by = Column(String(255), nullable=True)  # User who cleared
    cleared_at = Column(DateTime(timezone=True), nullable=True)
    
    # Alarm classification
    category = Column(String(64), nullable=True)  # Temperature, Vibration, Pressure, etc.
    subcategory = Column(String(64), nullable=True)  # More specific classification
    
    # Priority and escalation
    priority = Column(Integer, server_default=text('3'))  # 1=Critical, 2=High, 3=Medium, 4=Low
    escalation_level = Column(Integer, server_default=text('0'))  # Escalation level
    
    # Related information
    related_ticket_id = Column(Integer, ForeignKey('tickets.id', ondelete='SET NULL'), nullable=True)
    related_measurement_id = Column(String(255), nullable=True)  # Reference to measurement data
