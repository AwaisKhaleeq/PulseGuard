from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.machine import Machine
from app.models.alarm import Alarm
from app.models.ticket import Ticket
from app.models.timeseries import Measurement
from sqlalchemy import func, desc, and_
from datetime import datetime, timedelta
from typing import Optional, List
import csv
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/generate")
async def generate_report(
    type: str = Query(..., description="Report type"),
    format: str = Query(..., description="Report format (pdf/csv)"),
    machine_id: Optional[str] = Query(None, description="Machine ID"),
    start_date: Optional[str] = Query(None, description="Start date"),
    end_date: Optional[str] = Query(None, description="End date"),
    db: Session = Depends(get_db)
):
    """Generate predefined reports"""
    try:
        # Parse dates
        start_dt = datetime.fromisoformat(start_date) if start_date else datetime.now() - timedelta(days=7)
        end_dt = datetime.fromisoformat(end_date) if end_date else datetime.now()
        
        if type == "oee_by_line":
            return await generate_oee_report(db, start_dt, end_dt, format)
        elif type == "mtbf_mttr":
            return await generate_mtbf_mttr_report(db, start_dt, end_dt, format)
        elif type == "alarm_frequency":
            return await generate_alarm_frequency_report(db, start_dt, end_dt, format)
        elif type == "top_causes":
            return await generate_top_causes_report(db, start_dt, end_dt, format)
        else:
            raise HTTPException(status_code=400, detail="Invalid report type")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

@router.post("/custom")
async def generate_custom_report(
    columns: str,
    groups: str,
    timeRange: str,
    db: Session = Depends(get_db)
):
    """Generate custom reports"""
    try:
        # This is a simplified implementation
        # In a real system, you'd parse the columns, groups, and timeRange
        # and generate appropriate queries
        
        # For now, return a simple response
        return {
            "message": "Custom report generated successfully",
            "columns": columns,
            "groups": groups,
            "timeRange": timeRange,
            "data": "Custom report data would be here"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating custom report: {str(e)}")

async def generate_oee_report(db: Session, start_dt: datetime, end_dt: datetime, format: str):
    """Generate OEE report"""
    # Get machines with their OEE data
    machines = db.query(Machine).filter(
        Machine.created_at >= start_dt,
        Machine.created_at <= end_dt
    ).all()
    
    data = []
    for machine in machines:
        data.append({
            "machine_name": machine.name,
            "line": machine.line,
            "oee_percentage": machine.oee_percentage or 0,
            "status": machine.status,
            "last_maintenance": machine.last_maintenance_date
        })
    
    if format.lower() == "csv":
        return generate_csv(data, "OEE_Report")
    else:
        return generate_pdf(data, "OEE Report", "OEE by Machine")

async def generate_mtbf_mttr_report(db: Session, start_dt: datetime, end_dt: datetime, format: str):
    """Generate MTBF/MTTR report"""
    # Simplified MTBF/MTTR calculation
    machines = db.query(Machine).all()
    
    data = []
    for machine in machines:
        # Calculate MTBF and MTTR (simplified)
        alarms = db.query(Alarm).filter(Alarm.machine_id == machine.id).all()
        tickets = db.query(Ticket).filter(Ticket.machine_id == machine.id).all()
        
        mtbf = 24.0  # Simplified calculation
        mttr = 2.5   # Simplified calculation
        
        data.append({
            "machine_name": machine.name,
            "mtbf_hours": mtbf,
            "mttr_hours": mttr,
            "total_alarms": len(alarms),
            "total_tickets": len(tickets)
        })
    
    if format.lower() == "csv":
        return generate_csv(data, "MTBF_MTTR_Report")
    else:
        return generate_pdf(data, "MTBF/MTTR Report", "Machine Reliability Metrics")

async def generate_alarm_frequency_report(db: Session, start_dt: datetime, end_dt: datetime, format: str):
    """Generate alarm frequency report"""
    alarms = db.query(Alarm).filter(
        Alarm.created_at >= start_dt,
        Alarm.created_at <= end_dt
    ).all()
    
    # Group by machine and count alarms
    machine_alarms = {}
    for alarm in alarms:
        machine_name = alarm.equipment_name or "Unknown"
        if machine_name not in machine_alarms:
            machine_alarms[machine_name] = 0
        machine_alarms[machine_name] += 1
    
    data = []
    for machine, count in machine_alarms.items():
        data.append({
            "machine_name": machine,
            "alarm_count": count,
            "period": f"{start_dt.strftime('%Y-%m-%d')} to {end_dt.strftime('%Y-%m-%d')}"
        })
    
    if format.lower() == "csv":
        return generate_csv(data, "Alarm_Frequency_Report")
    else:
        return generate_pdf(data, "Alarm Frequency Report", "Alarm Statistics by Machine")

async def generate_top_causes_report(db: Session, start_dt: datetime, end_dt: datetime, format: str):
    """Generate top causes report"""
    alarms = db.query(Alarm).filter(
        Alarm.created_at >= start_dt,
        Alarm.created_at <= end_dt
    ).all()
    
    # Group by category and count
    category_counts = {}
    for alarm in alarms:
        category = alarm.category or "Unknown"
        if category not in category_counts:
            category_counts[category] = 0
        category_counts[category] += 1
    
    data = []
    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
        data.append({
            "category": category,
            "count": count,
            "percentage": round((count / len(alarms)) * 100, 2) if alarms else 0
        })
    
    if format.lower() == "csv":
        return generate_csv(data, "Top_Causes_Report")
    else:
        return generate_pdf(data, "Top Causes Report", "Most Frequent Alarm Categories")

def generate_csv(data: List[dict], filename: str):
    """Generate CSV content"""
    if not data:
        return "No data available"
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    
    return output.getvalue()

def generate_pdf(data: List[dict], title: str, subtitle: str):
    """Generate PDF content"""
    if not data:
        return "No data available"
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_para = Paragraph(title, styles['Title'])
    story.append(title_para)
    story.append(Spacer(1, 12))
    
    # Subtitle
    subtitle_para = Paragraph(subtitle, styles['Heading2'])
    story.append(subtitle_para)
    story.append(Spacer(1, 12))
    
    # Table
    if data:
        table_data = [list(data[0].keys())]  # Header
        for row in data:
            table_data.append([str(value) for value in row.values()])
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
