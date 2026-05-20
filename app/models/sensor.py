from sqlalchemy import Column, String, DateTime, text, Float, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    machine_id = Column(UUID(as_uuid=True), ForeignKey('machines.id', ondelete='CASCADE'), nullable=False)
    sensor_type = Column(String(64), nullable=False)
    unit = Column(String(32), nullable=True)
    min_threshold = Column(Float, nullable=True)
    max_threshold = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))

    __table_args__ = (UniqueConstraint('machine_id', 'sensor_type', name='uq_machine_sensor'),)
