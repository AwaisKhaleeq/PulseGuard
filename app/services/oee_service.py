from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import text

# Extremely simplified OEE example: availability based on % of minutes with any measurements in interval.
def compute_availability(db: Session, machine_id: str, start: datetime, end: datetime) -> float:
    # Count minutes having at least one measurement
    q = text("""
        SELECT date_trunc('minute', time) AS m, COUNT(*) 
        FROM measurements
        WHERE machine_id = :machine_id AND time BETWEEN :start AND :end
        GROUP BY m
    """)
    rows = db.execute(q, {"machine_id": machine_id, "start": start, "end": end}).fetchall()
    minutes_with_data = len(rows)
    total_minutes = max(1, int((end - start).total_seconds() // 60))
    return minutes_with_data / total_minutes

def compute_performance(db: Session, machine_id: str, start: datetime, end: datetime) -> float:
    # Placeholder for performance calculation: e.g., actual production vs. ideal production
    # For now, return a fixed value or a value based on some simple metric from measurements
    # Example: If 'production_count' is a sensor_type, we could use that.
    # For this example, we'll use a simplified approach.
    q = text("""
        SELECT SUM(value) FROM measurements
        WHERE machine_id = :machine_id AND sensor_type = 'production_count' AND time BETWEEN :start AND :end
    """)
    actual_production_result = db.execute(q, {"machine_id": machine_id, "start": start, "end": end}).fetchone()
    actual_production = actual_production_result[0] if actual_production_result and actual_production_result[0] is not None else 0

    # Assume an ideal production rate (e.g., 100 units per hour)
    total_hours = (end - start).total_seconds() / 3600
    ideal_production = total_hours * 100 # 100 units per hour as an example ideal rate

    if ideal_production == 0:
        return 0.0
    return min(1.0, actual_production / ideal_production)

def compute_quality(db: Session, machine_id: str, start: datetime, end: datetime) -> float:
    # Placeholder for quality calculation: e.g., good units vs. total units
    # For now, return a fixed value or a value based on some simple metric from measurements
    # Example: If 'defective_count' and 'total_production' are sensor_types.
    q_total = text("""
        SELECT SUM(value) FROM measurements
        WHERE machine_id = :machine_id AND sensor_type = 'production_count' AND time BETWEEN :start AND :end
    """)
    total_production_result = db.execute(q_total, {"machine_id": machine_id, "start": start, "end": end}).fetchone()
    total_production = total_production_result[0] if total_production_result and total_production_result[0] is not None else 0

    q_defective = text("""
        SELECT SUM(value) FROM measurements
        WHERE machine_id = :machine_id AND sensor_type = 'defective_count' AND time BETWEEN :start AND :end
    """)
    defective_production_result = db.execute(q_defective, {"machine_id": machine_id, "start": start, "end": end}).fetchone()
    defective_production = defective_production_result[0] if defective_production_result and defective_production_result[0] is not None else 0

    if total_production == 0:
        return 0.0
    return max(0.0, (total_production - defective_production) / total_production)

def compute_mtbf(db: Session, machine_id: str, start: datetime, end: datetime) -> float:
    # Count number of alarms (failures) in the time period
    q = text("""
        SELECT COUNT(*) 
        FROM alarms
        WHERE machine_id = :machine_id AND created_at BETWEEN :start AND :end
    """)
    result = db.execute(q, {"machine_id": machine_id, "start": start, "end": end}).fetchone()
    num_failures = result[0] if result else 0
    total_hours = (end - start).total_seconds() / 3600
    if num_failures == 0:
        return total_hours  # If no failures, MTBF is the total time
    return total_hours / num_failures

def basic_oee(db: Session, machine_id: str, start: datetime, end: datetime) -> dict:
    availability = compute_availability(db, machine_id, start, end)
    performance = compute_performance(db, machine_id, start, end)
    quality = compute_quality(db, machine_id, start, end)
    mtbf = compute_mtbf(db, machine_id, start, end)
    oee = availability * performance * quality
    return {"availability": availability, "performance": performance, "quality": quality, "mtbf": mtbf, "oee": oee}
