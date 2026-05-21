# 🔧 PulseGuard — Predictive Maintenance System

**PulseGuard** is a full-stack industrial platform that monitors factory machines in real time, detects abnormal sensor behaviour before it causes breakdowns, and manages the entire maintenance workflow — from alarm to resolved ticket — in one place.

---

## Why This Exists

Unplanned machine downtime is one of the most expensive problems in manufacturing. When a machine fails without warning, it halts production, damages equipment, and triggers emergency repair costs. Traditional scheduled maintenance doesn't solve this — it either happens too early (wasting resources) or too late (after the damage is done).

PulseGuard takes a different approach: **monitor the machine continuously, catch the warning signs early, and act before failure happens.**

The system was built to give factory engineers, maintenance teams, and plant managers a single platform where they can:

- See the live health of every machine on the floor
- Get automatically triggered alerts the moment a sensor reading goes out of range
- Assign and track maintenance jobs tied directly to those alerts
- Review the full history of what happened, when, and who acted on it
- Lay the groundwork for AI-driven failure prediction in the next phase

---

## What It Can Do

### 🏭 Machine & Sensor Management
Register every machine on your production floor and attach sensors to each one. Each sensor has configurable min/max thresholds for its readings. Supported sensor types include vibration, temperature, electrical current, and pressure — but any custom type can be added freely.

### 📡 Real-Time Data Ingestion
Sensor data flows into the system through three channels:
- **REST API** — any device or script can POST measurements directly
- **MQTT** — connects to any MQTT broker and listens to sensor topics automatically
- **OPC-UA** — integrates with industrial PLCs and SCADA systems via the OPC-UA protocol

Every incoming measurement is stored in a time-series database optimised for high-frequency telemetry.

### 🚨 Automatic Alarm Triggering
The moment a sensor reading exceeds its configured threshold, the system automatically creates an alarm. Alarms carry a severity level — `info`, `warning`, or `critical` — depending on how far out of range the value is. No manual monitoring required.

Alarms can be acknowledged by an operator and cleared once the issue is resolved, keeping the dashboard clean and actionable.

### 🎫 Maintenance Ticketing
Every alarm can generate a maintenance ticket. Tickets move through a lifecycle — `open` → `in progress` → `resolved` — and can be assigned to specific team members. This creates a direct traceable link between a sensor anomaly and the human action taken to fix it.

### 📊 OEE Monitoring
The system calculates **Overall Equipment Effectiveness (OEE)** per machine — a standard industry metric combining availability, performance, and quality. This gives managers a single number that reflects how productively a machine is actually running versus its theoretical capacity.

### 🔐 Role-Based Access
Three roles control what each user can do:

| Role | What they can do |
|------|-----------------|
| **Admin** | Full access — manage users, configure machines, delete records, view audit logs |
| **Operator** | Create and update machines, sensors, and tickets; acknowledge alarms — no deletion |
| **Viewer** | Read-only access to all dashboards and data |

Authentication is handled by **Keycloak** (enterprise SSO), with a JWT fallback available for development environments.

### 📋 Audit Trail
Every action in the system — creating a machine, acknowledging an alarm, closing a ticket — is recorded in an immutable audit log with a timestamp and the user who performed it. Nothing is lost, nothing can be quietly changed.

### 📁 Reports
Generate CSV or PDF reports for any machine over any time range. Useful for shift handovers, maintenance reviews, and compliance documentation.

### 🤖 AI-Ready Architecture
The backend includes a stub connector (`ai_adapter.py`) that is designed to send sensor data to an external AI/ML service and receive anomaly predictions back. Phase 3 of the project will plug a real machine learning model into this connector, enabling the system to predict failures before any threshold is even crossed.

---

## How It Works

Here is the full flow from sensor to screen:

```
Factory Machine
     │
     │  (vibration / temperature / current / pressure)
     ▼
Sensor Node
     │
     ├──── REST POST ────────────────────┐
     ├──── MQTT publish ─────────────────┤
     └──── OPC-UA data ─────────────────►│
                                         ▼
                               FastAPI Backend
                                    │
                          ┌─────────┴──────────┐
                          │                    │
                   Store in DB          Check thresholds
                (TimescaleDB)                  │
                                       Alarm triggered?
                                              │
                                        Yes ──► Create Alarm
                                              │
                                        Operator sees it
                                        on dashboard
                                              │
                                        Creates Ticket
                                              │
                                       Technician fixes it
                                              │
                                        Ticket closed
                                              │
                                        Audit log updated
```

**On the frontend**, the React dashboard polls the backend every 10 seconds and reflects all changes live — active alarms, machine states, open tickets, and sensor readings — without needing to refresh the page.

**Authentication flow:**
1. User opens the app and is redirected to Keycloak to log in
2. Keycloak returns a signed JWT token
3. Every API request from the frontend includes that token in the header
4. The backend verifies the token and checks the user's role before allowing any action

---

## Tech Stack

| What | How |
|------|-----|
| Backend API | FastAPI (Python) |
| Database | PostgreSQL 17 + TimescaleDB (time-series) |
| ORM | SQLAlchemy + Alembic migrations |
| Authentication | Keycloak SSO + JWT |
| Frontend | React.js (Vite) |
| MQTT ingestion | Paho MQTT |
| OPC-UA ingestion | asyncua |
| PDF generation | ReportLab |
| Containerisation | Docker + Docker Compose |

---

## Project Phases

| Phase | Status | What was built |
|-------|--------|----------------|
| **Phase 1** | ✅ Done | UI/UX design in Figma, entity modelling, system planning |
| **Phase 2** | ✅ Done | Full backend + frontend, database, auth, Docker, all dashboards live |
| **Phase 3** | 🔜 Next | AI anomaly detection, failure prediction, automated maintenance scheduling |

---

## Dashboards at a Glance

The frontend is organised into purpose-built screens:

- **Overview** — live snapshot of all machines, alarm counts, and OEE
- **Lines & Machines** — full machine registry grouped by production line
- **Hardware Configuration** — manage sensors and set thresholds per machine
- **Alarms & Events** — active and historical alarms with acknowledge/clear actions
- **Maintenance Planner** — ticket board with assignee and status tracking
- **AI Models** — model status and prediction results (Phase 3)
- **Data Sources** — MQTT/OPC-UA connection health and ingestion stats
- **Reports** — generate and download CSV/PDF reports
- **Users & Roles** — user management and role assignment (Admin only)
- **System & Audit** — full audit log of every system event

---

## Who It's For

- **Plant managers** who need visibility across the entire factory floor
- **Maintenance engineers** who respond to alarms and manage repair jobs
- **Data engineers** who want to pipe sensor data into an AI pipeline
- **Operations teams** who need documented proof of maintenance activities

---

*Phase 3 — AI-driven predictive analytics, real-time anomaly detection, and automated scheduling — is the next milestone for this platform.*
