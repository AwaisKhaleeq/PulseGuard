from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime, timedelta
from typing import Optional, List
from uuid import UUID
from app.models.alarm import Alarm
from app.models.sensor import Sensor
from app.models.timeseries import Measurement

class AlarmService:
    def __init__(self, db: Session):
        self.db = db

    def evaluate_thresholds(self, machine_id: UUID, sensor_type: str, value: float) -> Optional[Alarm]:
        """Evaluate if a measurement value triggers an alarm based on sensor thresholds"""
        # Find threshold configuration
        sensor = self.db.query(Sensor).filter(
            Sensor.machine_id == machine_id, 
            Sensor.sensor_type == sensor_type
        ).first()
        
        if not sensor:
            return None

        severity = None
        message = None
        
        # Check max threshold
        if sensor.max_threshold is not None and value > sensor.max_threshold:
            severity = "critical"
            message = f"{sensor_type} value {value:.2f} exceeded maximum threshold {sensor.max_threshold:.2f}"
        
        # Check min threshold
        elif sensor.min_threshold is not None and value < sensor.min_threshold:
            severity = "warning"
            message = f"{sensor_type} value {value:.2f} below minimum threshold {sensor.min_threshold:.2f}"

        if severity:
            # Check if there's already an active alarm for this condition
            existing_alarm = self.db.query(Alarm).filter(
                and_(
                    Alarm.machine_id == machine_id,
                    Alarm.sensor_type == sensor_type,
                    Alarm.severity == severity,
                    Alarm.cleared == False
                )
            ).first()
            
            if not existing_alarm:
                alarm = Alarm(
                    machine_id=machine_id, 
                    sensor_type=sensor_type, 
                    severity=severity, 
                    message=message
                )
                self.db.add(alarm)
                self.db.commit()
                self.db.refresh(alarm)
                return alarm
        
        return None

    def check_alarm_conditions(self, measurement: Measurement, sensor: Sensor) -> Optional[Alarm]:
        """Check alarm conditions for a measurement"""
        return self.evaluate_thresholds(measurement.machine_id, measurement.sensor_type, measurement.value)

    def acknowledge_alarm(self, alarm_id: int, user_email: str) -> bool:
        """Acknowledge an alarm"""
        alarm = self.db.get(Alarm, alarm_id)
        if not alarm:
            return False
        
        alarm.acknowledged = True
        alarm.updated_at = datetime.utcnow()
        self.db.commit()
        return True

    def bulk_acknowledge_alarms(self, alarm_ids: list[int], user_email: str) -> int:
        """Bulk acknowledge alarms"""
        alarms = self.db.query(Alarm).filter(Alarm.id.in_(alarm_ids)).all()
        count = 0
        for alarm in alarms:
            if not alarm.acknowledged:
                alarm.acknowledged = True
                alarm.updated_at = datetime.utcnow()
                count += 1
        self.db.commit()
        return count

    def clear_alarm(self, alarm_id: int, user_email: str) -> bool:
        """Clear an alarm"""
        alarm = self.db.get(Alarm, alarm_id)
        if not alarm:
            return False
        
        alarm.cleared = True
        alarm.updated_at = datetime.utcnow()
        self.db.commit()
        return True

    def get_active_alarms(self, machine_id: Optional[UUID] = None) -> List[Alarm]:
        """Get all active (non-cleared) alarms"""
        query = self.db.query(Alarm).filter(Alarm.cleared == False)
        
        if machine_id:
            query = query.filter(Alarm.machine_id == machine_id)
        
        return query.order_by(desc(Alarm.created_at)).all()

    def get_alarm_statistics(self) -> dict:
        """Get alarm statistics"""
        total_alarms = self.db.query(Alarm).count()
        active_alarms = self.db.query(Alarm).filter(Alarm.cleared == False).count()
        acknowledged_alarms = self.db.query(Alarm).filter(
            and_(Alarm.acknowledged == True, Alarm.cleared == False)
        ).count()
        
        critical_alarms = self.db.query(Alarm).filter(
            and_(Alarm.severity == "critical", Alarm.cleared == False)
        ).count()
        
        warning_alarms = self.db.query(Alarm).filter(
            and_(Alarm.severity == "warning", Alarm.cleared == False)
        ).count()
        
        return {
            "total_alarms": total_alarms,
            "active_alarms": active_alarms,
            "acknowledged_alarms": acknowledged_alarms,
            "critical_alarms": critical_alarms,
            "warning_alarms": warning_alarms
        }

# Legacy function for backward compatibility
def evaluate_thresholds(db: Session, machine_id: UUID, sensor_type: str, value: float) -> Optional[Alarm]:
    """Legacy function for backward compatibility"""
    service = AlarmService(db)
    return service.evaluate_thresholds(machine_id, sensor_type, value)
