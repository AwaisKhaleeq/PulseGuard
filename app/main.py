from fastapi import FastAPI
# from app.services.scheduler import start_scheduler
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import health, auth, machines, sensors, ingest, alarms, tickets, reports, audit, datasources, user_roles
from app.middleware import LoggingMiddleware
from app.core.logging import setup_logging, get_logger

# Setup logging
setup_logging(log_level=settings.LOG_LEVEL, log_format=settings.LOG_FORMAT)
logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Predictive Maintenance Backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware
app.add_middleware(LoggingMiddleware)

# Determine allowed origins - support both "*" wildcard and comma-separated list
_raw_origins = settings.ALLOWED_ORIGINS
_cors_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
if _raw_origins != "*":
    _cors_origins.extend([o.strip() for o in _raw_origins.split(",") if o.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(machines.router)
app.include_router(sensors.router)
app.include_router(ingest.router)
app.include_router(alarms.router)
app.include_router(tickets.router)
app.include_router(reports.router)
app.include_router(audit.router)
app.include_router(datasources.router)
app.include_router(user_roles.router)

@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {
        "app": settings.APP_NAME, 
        "env": settings.APP_ENV,
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Application startup", extra={"extra_fields": {"type": "application_event", "event": "startup"}})
    # start_scheduler()

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown", extra={"extra_fields": {"type": "application_event", "event": "shutdown"}})
