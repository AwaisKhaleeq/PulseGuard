#!/usr/bin/env python3
"""
Script to seed the database with initial data for the predictive maintenance backend.
"""

import sys
import os

# Add the current directory to the path
sys.path.append('.')

from app.db.session import SessionLocal
from app.models import User, Machine, Sensor, Alarm, Ticket
from app.api.core.security import get_password_hash

def seed():
    db = SessionLocal()

    try:
        # Create users
        admin = User(
            email="admin@example.com",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin User",
            role="admin"
        )
        user1 = User(
            email="user1@example.com",
            hashed_password=get_password_hash("user123"),
            full_name="User One",
            role="operator"
        )
        db.add(admin)
        db.add(user1)

        # Create machines
        machine1 = Machine(
            name="Machine A",
            line="Line 1",
            location="Factory 1"
        )
        machine2 = Machine(
            name="Machine B",
            line="Line 2",
            location="Factory 1"
        )
        db.add(machine1)
        db.add(machine2)
        db.commit()  # Commit to get IDs

        # Create sensors
        sensor1 = Sensor(
            machine_id=machine1.id,
            sensor_type="temperature",
            unit="C",
            min_threshold=20.0,
            max_threshold=80.0
        )
        sensor2 = Sensor(
            machine_id=machine1.id,
            sensor_type="vibration",
            unit="mm/s",
            min_threshold=0.0,
            max_threshold=10.0
        )
        sensor3 = Sensor(
            machine_id=machine2.id,
            sensor_type="pressure",
            unit="bar",
            min_threshold=1.0,
            max_threshold=5.0
        )
        db.add(sensor1)
        db.add(sensor2)
        db.add(sensor3)
        db.commit()

        # Create alarms
        alarm1 = Alarm(
            machine_id=machine1.id,
            sensor_type="temperature",
            severity="high",
            message="High temperature detected"
        )
        db.add(alarm1)
        db.commit()

        # Create tickets
        ticket1 = Ticket(
            machine_id=machine1.id,
            title="Maintenance Required",
            description="Check temperature sensor",
            status="open",
            alarm_id=alarm1.id
        )
        db.add(ticket1)
        db.commit()

        print("Database seeded successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed()
