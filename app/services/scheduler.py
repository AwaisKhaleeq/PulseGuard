from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from app.db import SessionLocal
from app.services.oee_service import basic_oee
from app.schemas.oee import OEEReportRequest
import os
import csv
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from uuid import uuid4

scheduler = BackgroundScheduler()

def generate_report_task(report_request: OEEReportRequest):
    db = SessionLocal()
    try:
        machine_id_str = str(report_request.machine_id)
        start = report_request.start_time
        end = report_request.end_time
        report_type = report_request.report_type
        email_to = report_request.email_to

        oee_data = basic_oee(db, machine_id_str, start, end)

        report_filename = f"reports/oee_report_{machine_id_str}_{start.date()}_{end.date()}"
        
        os.makedirs("reports", exist_ok=True)

        if report_type == "csv":
            filename = f"{report_filename}.csv"
            with open(filename, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["metric", "value"])
                for k, v in oee_data.items():
                    writer.writerow([k, v])
        elif report_type == "pdf":
            filename = f"{report_filename}.pdf"
            buf = BytesIO()
            c = canvas.Canvas(buf, pagesize=A4)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(72, 800, "OEE Report")
            c.setFont("Helvetica", 12)
            y = 770
            c.drawString(72, y, f"Machine: {machine_id_str}"); y -= 20
            c.drawString(72, y, f"Start: {start.isoformat()}"); y -= 20
            c.drawString(72, y, f"End:   {end.isoformat()}"); y -= 40
            for k, v in oee_data.items():
                c.drawString(72, y, f"{k.title()}: {v:.4f}")
                y -= 20
            c.showPage(); c.save()
            with open(filename, "wb") as f:
                f.write(buf.getvalue())
        
        print(f"Generated {report_type} report: {filename}")
        if email_to:
            print(f"Simulating email send to {email_to} with report {filename}")

    finally:
        db.close()

def schedule_report_job(report_request: OEEReportRequest):
    job_id = str(uuid4())
    # For simplicity, scheduling immediately for demonstration.
    # In a real scenario, you'd parse report_request.schedule_interval
    # and schedule accordingly (e.g., daily, weekly).
    scheduler.add_job(
        generate_report_task, 
        'date', 
        run_date=datetime.now() + timedelta(seconds=10), # Schedule 10 seconds from now
        args=[report_request], 
        id=job_id, 
        replace_existing=True
    )
    return job_id

def start_scheduler():
    # Example of a recurring job, if needed.
    # scheduler.add_job(generate_scheduled_reports_daily, 'interval', hours=24)
    scheduler.start()

# This function is no longer needed as scheduling is dynamic via API
# def generate_scheduled_reports_daily():
#     db = SessionLocal()
#     try:
#         machine_ids = get_all_machine_ids(db)
#         end = datetime.utcnow()
#         start = end - timedelta(days=1)
#         for machine_id in machine_ids:
#             report_request = OEEReportRequest(
#                 machine_id=machine_id,
#                 start_time=start,
#                 end_time=end,
#                 report_type="csv", # Default to CSV for daily scheduled reports
#                 email_to="admin@example.com" # Default email for daily reports
#             )
#             generate_report_task(report_request)
#     finally:
#         db.close()

# def get_all_machine_ids(db):
#     result = db.execute("SELECT id FROM machines").fetchall()
#     return [row[0] for row in result]
