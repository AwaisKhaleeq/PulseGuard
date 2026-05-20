from sqlalchemy import Column, String, DateTime, text, Float, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class Machine(Base):
    __tablename__ = "machines"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    name = Column(String(255), nullable=False, unique=True)
    line = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    
    # Machine status and metrics
    status = Column(String(32), nullable=False, server_default='stopped')  # running, stopped, warning, critical, maintenance
    oee_percentage = Column(Float, nullable=True)  # Overall Equipment Effectiveness
    anomaly_score = Column(Float, nullable=True)  # AI anomaly detection score
    
    # Maintenance information
    last_maintenance_date = Column(DateTime(timezone=True), nullable=True)
    next_maintenance_date = Column(DateTime(timezone=True), nullable=True)
    maintenance_interval_days = Column(Integer, nullable=True)
    
    # Machine specifications
    machine_type = Column(String(100), nullable=True)  # Pressmaschine, Extruder, etc.
    manufacturer = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    
    # Operational settings
    is_active = Column(Boolean, server_default=text('true'))
    auto_maintenance_enabled = Column(Boolean, server_default=text('false'))
    
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))
