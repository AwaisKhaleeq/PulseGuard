from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB, UUID
from app.models.base import Base

class Measurement(Base):
    __tablename__ = "measurements"

    time = Column(DateTime(timezone=True), nullable=False, primary_key=True)
    machine_id = Column(UUID(as_uuid=True), ForeignKey('machines.id', ondelete='CASCADE'), primary_key=True, nullable=False)
    sensor_type = Column(String(64), primary_key=True, nullable=False)
    value = Column(Float, nullable=False)
    meta = Column(JSONB, nullable=True)

Index('ix_measurements_machine_time', Measurement.machine_id, Measurement.time)
