from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from datetime import datetime
from app.db import get_db
from app.models.datasource import DataSource
from app.schemas.datasource import (
    DataSourceCreate, 
    DataSourceRead, 
    DataSourceUpdate,
    DataSourceTestRequest,
    DataSourceTestResponse
)
from app.auth.login import require_roles
from app.services.datasource_service import DataSourceService

router = APIRouter(prefix="/datasources", tags=["datasources"])

@router.post("/", response_model=DataSourceRead)
def create_datasource(
    payload: DataSourceCreate, 
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin', 'operator'))
):
    """Create a new data source configuration"""
    # Check if datasource name already exists
    existing_datasource = db.query(DataSource).filter(DataSource.name == payload.name).first()
    if existing_datasource:
        raise HTTPException(status_code=400, detail="Data source with this name already exists")
    
    datasource = DataSource(**payload.model_dump())
    db.add(datasource)
    db.commit()
    db.refresh(datasource)
    return datasource

@router.get("/", response_model=List[DataSourceRead])
def list_datasources(
    protocol: Optional[str] = Query(None),
    connection_status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db), 
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """List all data sources with optional filtering"""
    query = db.query(DataSource)
    
    if protocol:
        query = query.filter(DataSource.protocol == protocol)
    
    if connection_status:
        query = query.filter(DataSource.connection_status == connection_status)
    
    return query.order_by(DataSource.name).offset(skip).limit(limit).all()

@router.get("/{datasource_id}", response_model=DataSourceRead)
def get_datasource(
    datasource_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """Get a specific data source by ID"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    return datasource

@router.put("/{datasource_id}", response_model=DataSourceRead)
def update_datasource(
    datasource_id: UUID,
    payload: DataSourceUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator'))
):
    """Update a data source configuration"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    # Check if new name conflicts with existing datasource
    if payload.name and payload.name != datasource.name:
        existing_datasource = db.query(DataSource).filter(DataSource.name == payload.name).first()
        if existing_datasource:
            raise HTTPException(status_code=400, detail="Data source with this name already exists")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(datasource, field, value)
    
    datasource.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(datasource)
    return datasource

@router.delete("/{datasource_id}")
def delete_datasource(
    datasource_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Delete a data source configuration"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    db.delete(datasource)
    db.commit()
    return {"message": "Data source deleted successfully"}

@router.post("/{datasource_id}/test", response_model=DataSourceTestResponse)
def test_datasource_connection(
    datasource_id: UUID,
    test_config: Optional[DataSourceTestRequest] = None,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator'))
):
    """Test connection to a data source"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    datasource_service = DataSourceService(db)
    result = datasource_service.test_connection(datasource, test_config)
    return result

@router.post("/{datasource_id}/connect")
def connect_datasource(
    datasource_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator'))
):
    """Start connection to a data source"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    datasource_service = DataSourceService(db)
    success = datasource_service.start_connection(datasource)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to start connection")
    
    return {"message": "Data source connection started successfully"}

@router.post("/{datasource_id}/disconnect")
def disconnect_datasource(
    datasource_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator'))
):
    """Stop connection to a data source"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    datasource_service = DataSourceService(db)
    success = datasource_service.stop_connection(datasource)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to stop connection")
    
    return {"message": "Data source connection stopped successfully"}

@router.get("/{datasource_id}/status")
def get_datasource_status(
    datasource_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """Get real-time status of a data source"""
    datasource = db.get(DataSource, datasource_id)
    if not datasource:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    datasource_service = DataSourceService(db)
    status = datasource_service.get_connection_status(datasource)
    return status

@router.get("/statistics/summary")
def get_datasource_statistics(
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """Get data source statistics"""
    total_datasources = db.query(DataSource).count()
    connected_datasources = db.query(DataSource).filter(DataSource.connection_status == 'connected').count()
    disconnected_datasources = db.query(DataSource).filter(DataSource.connection_status == 'disconnected').count()
    error_datasources = db.query(DataSource).filter(DataSource.connection_status == 'error').count()
    
    # Group by protocol
    protocol_stats = {}
    for protocol in ['MQTT', 'OPC_UA', 'MODBUS', 'REST', 'CSV']:
        count = db.query(DataSource).filter(DataSource.protocol == protocol).count()
        protocol_stats[protocol] = count
    
    return {
        "total_datasources": total_datasources,
        "connected_datasources": connected_datasources,
        "disconnected_datasources": disconnected_datasources,
        "error_datasources": error_datasources,
        "protocol_statistics": protocol_stats
    }
