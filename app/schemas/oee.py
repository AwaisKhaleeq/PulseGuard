from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID

class OEEMetrics(BaseModel):
    availability: float
    performance: float
    quality: float
    mtbf: float
    oee: float

class OEEReportRequest(BaseModel):
    machine_id: UUID
    start_time: datetime
    end_time: datetime
    report_type: str # "csv" or "pdf"
    email_to: Optional[str] = None # For scheduled reports

class ScheduledReport(BaseModel):
    id: UUID
    machine_id: UUID
    report_type: str
    schedule_interval: str # e.g., "daily", "weekly", "monthly"
    email_to: str
    created_at: datetime
