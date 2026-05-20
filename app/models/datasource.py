from sqlalchemy import Column, String, Boolean, Integer, DateTime, text, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    name = Column(String(255), nullable=False, unique=True)
    protocol = Column(String(32), nullable=False)  # MQTT, OPC_UA, MODBUS, REST, CSV
    connection_status = Column(String(32), nullable=False, server_default='disconnected')  # connected, disconnected, error
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)
    
    # Connection settings (stored as JSON)
    connection_config = Column(JSON, nullable=True)
    
    # Protocol-specific settings
    broker_url = Column(String(512), nullable=True)  # For MQTT
    port = Column(Integer, nullable=True)
    client_id = Column(String(255), nullable=True)  # For MQTT
    keep_alive = Column(Integer, nullable=True)  # For MQTT
    clean_session = Column(Boolean, server_default=text('true'))  # For MQTT
    session_timeout = Column(Integer, nullable=True)  # For MQTT
    
    # Security settings
    use_tls = Column(Boolean, server_default=text('false'))
    username = Column(String(255), nullable=True)
    password = Column(String(255), nullable=True)  # Should be encrypted
    ca_certificate = Column(String(2048), nullable=True)
    client_certificate = Column(String(2048), nullable=True)
    client_key = Column(String(2048), nullable=True)
    tls_version = Column(String(16), nullable=True)
    
    # Topic/Endpoint settings
    topic_filter = Column(String(512), nullable=True)  # For MQTT
    qos_level = Column(Integer, server_default=text('0'))  # For MQTT
    process_retained_messages = Column(Boolean, server_default=text('false'))  # For MQTT
    
    # Performance settings
    max_inflight_messages = Column(Integer, nullable=True)
    reconnect_delay = Column(Integer, nullable=True)
    max_payload_size = Column(Integer, nullable=True)
    compression = Column(String(32), nullable=True)
    
    # Data processing settings
    payload_format = Column(String(32), server_default='JSON')  # JSON, XML, CSV
    schema_version = Column(String(32), nullable=True)
    timestamp_source = Column(String(32), server_default='payload')  # payload, server
    timezone = Column(String(64), server_default='UTC')
    
    # Deduplication settings
    deduplication_key = Column(String(255), nullable=True)
    enable_deduplication = Column(Boolean, server_default=text('false'))
    
    # Database mapping settings
    database_type = Column(String(32), nullable=True)  # InfluxDB, TimescaleDB
    database_host = Column(String(255), nullable=True)
    database_name = Column(String(255), nullable=True)
    measurement_name = Column(String(255), nullable=True)
    tags_mapping = Column(JSON, nullable=True)
    fields_mapping = Column(JSON, nullable=True)
    
    # Retention policy
    raw_data_retention = Column(String(32), nullable=True)  # 1 month, 1 year, etc.
    aggregate_1min_retention = Column(String(32), nullable=True)
    aggregate_15min_retention = Column(String(32), nullable=True)
    
    # Offline buffer settings
    enable_store_forward = Column(Boolean, server_default=text('false'))
    buffer_path = Column(String(512), nullable=True)
    max_buffer_size = Column(String(32), nullable=True)  # MB, GB
    buffer_retention = Column(String(32), nullable=True)  # hours, days
    
    # Access control
    allowed_topic_patterns = Column(JSON, nullable=True)
    denied_topic_patterns = Column(JSON, nullable=True)
    enable_acl = Column(Boolean, server_default=text('false'))
    
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))
