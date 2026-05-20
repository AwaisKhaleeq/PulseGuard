from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

class DataSourceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    protocol: str = Field(..., pattern="^(MQTT|OPC_UA|MODBUS|REST|CSV)$")
    broker_url: Optional[str] = None
    port: Optional[int] = Field(None, ge=1, le=65535)
    client_id: Optional[str] = None
    keep_alive: Optional[int] = Field(None, ge=0, le=65535)
    clean_session: Optional[bool] = True
    session_timeout: Optional[int] = Field(None, ge=0, le=65535)
    use_tls: Optional[bool] = False
    username: Optional[str] = None
    password: Optional[str] = None
    ca_certificate: Optional[str] = None
    client_certificate: Optional[str] = None
    client_key: Optional[str] = None
    tls_version: Optional[str] = None
    topic_filter: Optional[str] = None
    qos_level: Optional[int] = Field(None, ge=0, le=2)
    process_retained_messages: Optional[bool] = False
    max_inflight_messages: Optional[int] = Field(None, ge=1)
    reconnect_delay: Optional[int] = Field(None, ge=0)
    max_payload_size: Optional[int] = Field(None, ge=1)
    compression: Optional[str] = None
    payload_format: Optional[str] = Field("JSON", pattern="^(JSON|XML|CSV)$")
    schema_version: Optional[str] = None
    timestamp_source: Optional[str] = Field("payload", pattern="^(payload|server)$")
    timezone: Optional[str] = "UTC"
    deduplication_key: Optional[str] = None
    enable_deduplication: Optional[bool] = False
    database_type: Optional[str] = None
    database_host: Optional[str] = None
    database_name: Optional[str] = None
    measurement_name: Optional[str] = None
    tags_mapping: Optional[Dict[str, Any]] = None
    fields_mapping: Optional[Dict[str, Any]] = None
    raw_data_retention: Optional[str] = None
    aggregate_1min_retention: Optional[str] = None
    aggregate_15min_retention: Optional[str] = None
    enable_store_forward: Optional[bool] = False
    buffer_path: Optional[str] = None
    max_buffer_size: Optional[str] = None
    buffer_retention: Optional[str] = None
    allowed_topic_patterns: Optional[List[str]] = None
    denied_topic_patterns: Optional[List[str]] = None
    enable_acl: Optional[bool] = False

class DataSourceCreate(DataSourceBase):
    pass

class DataSourceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    protocol: Optional[str] = Field(None, pattern="^(MQTT|OPC_UA|MODBUS|REST|CSV)$")
    broker_url: Optional[str] = None
    port: Optional[int] = Field(None, ge=1, le=65535)
    client_id: Optional[str] = None
    keep_alive: Optional[int] = Field(None, ge=0, le=65535)
    clean_session: Optional[bool] = None
    session_timeout: Optional[int] = Field(None, ge=0, le=65535)
    use_tls: Optional[bool] = None
    username: Optional[str] = None
    password: Optional[str] = None
    ca_certificate: Optional[str] = None
    client_certificate: Optional[str] = None
    client_key: Optional[str] = None
    tls_version: Optional[str] = None
    topic_filter: Optional[str] = None
    qos_level: Optional[int] = Field(None, ge=0, le=2)
    process_retained_messages: Optional[bool] = None
    max_inflight_messages: Optional[int] = Field(None, ge=1)
    reconnect_delay: Optional[int] = Field(None, ge=0)
    max_payload_size: Optional[int] = Field(None, ge=1)
    compression: Optional[str] = None
    payload_format: Optional[str] = Field(None, pattern="^(JSON|XML|CSV)$")
    schema_version: Optional[str] = None
    timestamp_source: Optional[str] = Field(None, pattern="^(payload|server)$")
    timezone: Optional[str] = None
    deduplication_key: Optional[str] = None
    enable_deduplication: Optional[bool] = None
    database_type: Optional[str] = None
    database_host: Optional[str] = None
    database_name: Optional[str] = None
    measurement_name: Optional[str] = None
    tags_mapping: Optional[Dict[str, Any]] = None
    fields_mapping: Optional[Dict[str, Any]] = None
    raw_data_retention: Optional[str] = None
    aggregate_1min_retention: Optional[str] = None
    aggregate_15min_retention: Optional[str] = None
    enable_store_forward: Optional[bool] = None
    buffer_path: Optional[str] = None
    max_buffer_size: Optional[str] = None
    buffer_retention: Optional[str] = None
    allowed_topic_patterns: Optional[List[str]] = None
    denied_topic_patterns: Optional[List[str]] = None
    enable_acl: Optional[bool] = None

class DataSourceRead(DataSourceBase):
    id: UUID
    connection_status: str
    last_heartbeat: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DataSourceTestRequest(BaseModel):
    broker_url: Optional[str] = None
    port: Optional[int] = None
    username: Optional[str] = None
    password: Optional[str] = None
    use_tls: Optional[bool] = False
    ca_certificate: Optional[str] = None
    client_certificate: Optional[str] = None
    client_key: Optional[str] = None

class DataSourceTestResponse(BaseModel):
    success: bool
    message: str
    connection_time: Optional[float] = None
    error_details: Optional[str] = None
