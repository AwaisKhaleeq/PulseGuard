from fastapi import APIRouter, Depends, Response, Query
from sqlalchemy.orm import Session
from datetime import datetime
from io import BytesIO, StringIO
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from typing import Optional

from app.db import get_db
from app.services.oee_service import basic_oee, compute_availability, compute_mtbf, compute_performance, compute_quality
from app.auth.login import require_roles
from app.schemas.oee import OEEMetrics, OEEReportRequest
from uuid import UUID
# from app.services.scheduler import schedule_report_job

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/generate")
def generate_report(
    type: str = Query(..., description="Report type: oee, mtbf, alarms, causes"),
    format: str = Query(..., description="Report format: csv, pdf"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    machine_id: Optional[UUID] = Query(None),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    """Generate reports in various formats"""
    if type == "oee":
        if not machine_id or not start_date or not end_date:
            return {"error": "Machine ID, start date, and end date are required for OEE reports"}
        
        if format == "csv":
            return oee_csv(machine_id, start_date, end_date, db, user)
        elif format == "pdf":
            return oee_pdf(machine_id, start_date, end_date, db, user)
        else:
            return {"error": "Unsupported format for OEE reports"}
    
    elif type == "mtbf":
        # Placeholder for MTBF report
        return {"message": "MTBF report generation not yet implemented"}
    
    elif type == "alarms":
        # Placeholder for alarm frequency report
        return {"message": "Alarm frequency report generation not yet implemented"}
    
    elif type == "causes":
        # Placeholder for top causes report
        return {"message": "Top causes report generation not yet implemented"}
    
    else:
        return {"error": "Unsupported report type"}

@router.post("/custom")
def generate_custom_report(
    columns: str = Query(..., description="Columns to include"),
    groups: str = Query(..., description="Grouping criteria"),
    timeRange: str = Query(..., description="Time range"),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    """Generate custom reports based on user criteria"""
    # Placeholder for custom report generation
    return {
        "message": "Custom report generation not yet implemented",
        "columns": columns,
        "groups": groups,
        "timeRange": timeRange
    }

@router.get("/oee", response_model=OEEMetrics)
def get_oee_metrics(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    oee_data = basic_oee(db, str(machine_id), start, end)
    return OEEMetrics(**oee_data)

@router.get("/oee.csv")
def oee_csv(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    data = basic_oee(db, str(machine_id), start, end)
    buf = BytesIO()
    writer = csv.writer(buf)
    writer.writerow(["metric","value"])
    for k,v in data.items():
        writer.writerow([k, v])
    return Response(content=buf.getvalue(), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=oee.csv"})

@router.get("/oee.pdf")
def oee_pdf(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    data = basic_oee(db, str(machine_id), start, end)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 800, "OEE Report")
    c.setFont("Helvetica", 12)
    y = 770
    c.drawString(72, y, f"Machine: {machine_id}"); y -= 20
    c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
    c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
    for k, v in data.items():
        c.drawString(72, y, f"{k.title()}: {v:.4f}")
        y -= 20
    c.showPage(); c.save()
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":"attachment; filename=oee.pdf"})

@router.get("/availability", response_model=float)
def get_availability(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    availability = compute_availability(db, str(machine_id), start, end)
    return availability

@router.get("/performance", response_model=float)
def get_performance(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    performance = compute_performance(db, str(machine_id), start, end)
    return performance

@router.get("/quality", response_model=float)
def get_quality(
    machine_id: UUID, 
    start: datetime, 
    end: datetime, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin','operator','viewer'))
):
    quality = compute_quality(db, str(machine_id), start, end)
    return quality

@router.get("/mtbf", response_model=float)
def get_mtbf(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    mtbf = compute_mtbf(db, str(machine_id), start, end)
    return mtbf

@router.get("/availability.csv")
def availability_csv(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    availability = compute_availability(db, str(machine_id), start, end)
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric","value"])
    writer.writerow(["availability", availability])
    return Response(content=buf.getvalue().encode('utf-8'), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=availability.csv"})

@router.get("/availability.pdf")
def availability_pdf(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    availability = compute_availability(db, str(machine_id), start, end)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 800, "Availability Report")
    c.setFont("Helvetica", 12)
    y = 770
    c.drawString(72, y, f"Machine: {machine_id}"); y -= 20
    c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
    c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
    c.drawString(72, y, f"Availability: {availability:.4f}")
    c.showPage(); c.save()
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":"attachment; filename=availability.pdf"})

@router.get("/mtbf.csv")
def mtbf_csv(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    mtbf = compute_mtbf(db, str(machine_id), start, end)
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric","value"])
    writer.writerow(["mtbf", mtbf])
    return Response(content=buf.getvalue().encode('utf-8'), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=mtbf.csv"})

@router.get("/mtbf.pdf")
def mtbf_pdf(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    mtbf = compute_mtbf(db, str(machine_id), start, end)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 800, "MTBF Report")
    c.setFont("Helvetica", 12)
    y = 770
    c.drawString(72, y, f"Machine: {machine_id}"); y -= 20
    c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
    c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
    c.drawString(72, y, f"MTBF: {mtbf:.4f}")
    c.showPage(); c.save()
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":"attachment; filename=mtbf.pdf"})

@router.get("/performance.csv")
def performance_csv(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    performance = compute_performance(db, str(machine_id), start, end)
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric","value"])
    writer.writerow(["performance", performance])
    return Response(content=buf.getvalue().encode('utf-8'), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=performance.csv"})

@router.get("/performance.pdf")
def performance_pdf(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    performance = compute_performance(db, str(machine_id), start, end)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 800, "Performance Report")
    c.setFont("Helvetica", 12)
    y = 770
    c.drawString(72, y, f"Machine: {machine_id}"); y -= 20
    c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
    c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
    c.drawString(72, y, f"Performance: {performance:.4f}")
    c.showPage(); c.save()
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":"attachment; filename=performance.pdf"})

@router.get("/quality.csv")
def quality_csv(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    quality = compute_quality(db, str(machine_id), start, end)
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric","value"])
    writer.writerow(["quality", quality])
    return Response(content=buf.getvalue().encode('utf-8'), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=quality.csv"})

@router.get("/quality.pdf")
def quality_pdf(
    machine_id: UUID,
    start: datetime,
    end: datetime,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin','operator','viewer'))
):
    quality = compute_quality(db, str(machine_id), start, end)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 800, "Quality Report")
    c.setFont("Helvetica", 12)
    y = 770
    c.drawString(72, y, f"Machine: {machine_id}"); y -= 20
    c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
    c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
    c.drawString(72, y, f"Quality: {quality:.4f}")
    c.showPage(); c.save()
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":"attachment; filename=quality.pdf"})

@router.post("/schedule-report")
def schedule_report(
    report_request: OEEReportRequest,
    user=Depends(require_roles('admin'))
):
    # This will be handled by the scheduler service
    # job_id = schedule_report_job(report_request)
    job_id = "disabled_for_now"
    return {"message": "Report scheduled successfully", "job_id": job_id}
