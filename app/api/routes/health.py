from fastapi import APIRouter, HTTPException, Header
from app.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/health/migrate")
def run_migrations(x_migration_secret: str | None = Header(None, alias="X-Migration-Secret")):
    if not settings.MIGRATION_SECRET:
        raise HTTPException(
            status_code=500,
            detail="MIGRATION_SECRET is not configured on the server."
        )
    
    if x_migration_secret != settings.MIGRATION_SECRET:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: Invalid migration secret."
        )
    
    try:
        from alembic.config import Config
        from alembic import command
        
        logger.info("Running database migrations programmatically...")
        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
        logger.info("Migrations completed successfully.")
        
        # Now seed database
        logger.info("Running database seeding programmatically...")
        from app.db.session import SessionLocal
        from seed_phase2 import (
            create_initial_roles,
            create_initial_permissions,
            assign_permissions_to_roles,
            create_initial_security_policies,
            create_sample_data_sources,
            create_sample_machines,
            create_sample_alarms,
            create_sample_tickets,
            create_admin_user
        )
        
        db = SessionLocal()
        try:
            create_admin_user(db)
            create_initial_roles(db)
            create_initial_permissions(db)
            assign_permissions_to_roles(db)
            create_initial_security_policies(db)
            create_sample_data_sources(db)
            create_sample_machines(db)
            create_sample_alarms(db)
            create_sample_tickets(db)
        finally:
            db.close()
            
        logger.info("Seeding completed successfully.")
        
        return {"status": "success", "detail": "Migrations and seeding executed successfully."}
    except Exception as e:
        logger.exception("Failed to run migrations and seeding")
        raise HTTPException(
            status_code=500,
            detail=f"Migration failed: {str(e)}"
        )

