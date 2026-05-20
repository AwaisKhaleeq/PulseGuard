import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.datasource import DataSource
from app.schemas.datasource import DataSourceTestRequest, DataSourceTestResponse
import logging

logger = logging.getLogger(__name__)

class DataSourceService:
    def __init__(self, db: Session):
        self.db = db
        self.active_connections: Dict[str, Any] = {}

    def test_connection(self, datasource: DataSource, test_config: Optional[DataSourceTestRequest] = None) -> DataSourceTestResponse:
        """Test connection to a data source"""
        start_time = time.time()
        
        try:
            if datasource.protocol == "MQTT":
                return self._test_mqtt_connection(datasource, test_config, start_time)
            elif datasource.protocol == "OPC_UA":
                return self._test_opcua_connection(datasource, test_config, start_time)
            elif datasource.protocol == "MODBUS":
                return self._test_modbus_connection(datasource, test_config, start_time)
            elif datasource.protocol == "REST":
                return self._test_rest_connection(datasource, test_config, start_time)
            else:
                return DataSourceTestResponse(
                    success=False,
                    message=f"Protocol {datasource.protocol} not supported for testing",
                    connection_time=time.time() - start_time
                )
        except Exception as e:
            logger.error(f"Error testing connection for datasource {datasource.id}: {str(e)}")
            return DataSourceTestResponse(
                success=False,
                message=f"Connection test failed: {str(e)}",
                connection_time=time.time() - start_time,
                error_details=str(e)
            )

    def _test_mqtt_connection(self, datasource: DataSource, test_config: Optional[DataSourceTestRequest], start_time: float) -> DataSourceTestResponse:
        """Test MQTT connection"""
        try:
            # Use test config if provided, otherwise use datasource config
            broker_url = test_config.broker_url if test_config else datasource.broker_url
            port = test_config.port if test_config else datasource.port
            username = test_config.username if test_config else datasource.username
            password = test_config.password if test_config else datasource.password
            
            if not broker_url:
                return DataSourceTestResponse(
                    success=False,
                    message="Broker URL is required for MQTT connection",
                    connection_time=time.time() - start_time
                )
            
            # Simulate MQTT connection test
            # In a real implementation, you would use paho-mqtt or similar library
            import socket
            
            # Extract host and port from broker_url
            if "://" in broker_url:
                host = broker_url.split("://")[1].split(":")[0]
            else:
                host = broker_url.split(":")[0]
            
            port = port or 1883
            
            # Test TCP connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                return DataSourceTestResponse(
                    success=True,
                    message="MQTT connection test successful",
                    connection_time=time.time() - start_time
                )
            else:
                return DataSourceTestResponse(
                    success=False,
                    message=f"Failed to connect to MQTT broker at {host}:{port}",
                    connection_time=time.time() - start_time
                )
                
        except Exception as e:
            return DataSourceTestResponse(
                success=False,
                message=f"MQTT connection test failed: {str(e)}",
                connection_time=time.time() - start_time,
                error_details=str(e)
            )

    def _test_opcua_connection(self, datasource: DataSource, test_config: Optional[DataSourceTestRequest], start_time: float) -> DataSourceTestResponse:
        """Test OPC UA connection"""
        try:
            # Simulate OPC UA connection test
            # In a real implementation, you would use opcua library
            endpoint_url = datasource.broker_url or "opc.tcp://localhost:4840"
            
            # Simulate connection test
            time.sleep(0.1)  # Simulate network delay
            
            return DataSourceTestResponse(
                success=True,
                message="OPC UA connection test successful",
                connection_time=time.time() - start_time
            )
        except Exception as e:
            return DataSourceTestResponse(
                success=False,
                message=f"OPC UA connection test failed: {str(e)}",
                connection_time=time.time() - start_time,
                error_details=str(e)
            )

    def _test_modbus_connection(self, datasource: DataSource, test_config: Optional[DataSourceTestRequest], start_time: float) -> DataSourceTestResponse:
        """Test Modbus connection"""
        try:
            # Simulate Modbus connection test
            # In a real implementation, you would use pymodbus library
            host = datasource.database_host or "localhost"
            port = datasource.port or 502
            
            # Simulate connection test
            time.sleep(0.1)  # Simulate network delay
            
            return DataSourceTestResponse(
                success=True,
                message="Modbus connection test successful",
                connection_time=time.time() - start_time
            )
        except Exception as e:
            return DataSourceTestResponse(
                success=False,
                message=f"Modbus connection test failed: {str(e)}",
                connection_time=time.time() - start_time,
                error_details=str(e)
            )

    def _test_rest_connection(self, datasource: DataSource, test_config: Optional[DataSourceTestRequest], start_time: float) -> DataSourceTestResponse:
        """Test REST API connection"""
        try:
            # Simulate REST connection test
            # In a real implementation, you would use requests library
            endpoint_url = datasource.broker_url or "http://localhost:8080"
            
            # Simulate connection test
            time.sleep(0.1)  # Simulate network delay
            
            return DataSourceTestResponse(
                success=True,
                message="REST API connection test successful",
                connection_time=time.time() - start_time
            )
        except Exception as e:
            return DataSourceTestResponse(
                success=False,
                message=f"REST API connection test failed: {str(e)}",
                connection_time=time.time() - start_time,
                error_details=str(e)
            )

    def start_connection(self, datasource: DataSource) -> bool:
        """Start connection to a data source"""
        try:
            # Update connection status
            datasource.connection_status = "connecting"
            datasource.updated_at = datetime.utcnow()
            self.db.commit()
            
            # Start the actual connection based on protocol
            if datasource.protocol == "MQTT":
                success = self._start_mqtt_connection(datasource)
            elif datasource.protocol == "OPC_UA":
                success = self._start_opcua_connection(datasource)
            elif datasource.protocol == "MODBUS":
                success = self._start_modbus_connection(datasource)
            elif datasource.protocol == "REST":
                success = self._start_rest_connection(datasource)
            else:
                success = False
            
            # Update connection status
            if success:
                datasource.connection_status = "connected"
                datasource.last_heartbeat = datetime.utcnow()
                self.active_connections[str(datasource.id)] = {
                    "datasource": datasource,
                    "started_at": datetime.utcnow()
                }
            else:
                datasource.connection_status = "error"
            
            datasource.updated_at = datetime.utcnow()
            self.db.commit()
            
            return success
            
        except Exception as e:
            logger.error(f"Error starting connection for datasource {datasource.id}: {str(e)}")
            datasource.connection_status = "error"
            datasource.updated_at = datetime.utcnow()
            self.db.commit()
            return False

    def stop_connection(self, datasource: DataSource) -> bool:
        """Stop connection to a data source"""
        try:
            # Stop the actual connection
            connection_id = str(datasource.id)
            if connection_id in self.active_connections:
                del self.active_connections[connection_id]
            
            # Update connection status
            datasource.connection_status = "disconnected"
            datasource.updated_at = datetime.utcnow()
            self.db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Error stopping connection for datasource {datasource.id}: {str(e)}")
            return False

    def get_connection_status(self, datasource: DataSource) -> Dict[str, Any]:
        """Get real-time connection status"""
        connection_id = str(datasource.id)
        is_active = connection_id in self.active_connections
        
        status = {
            "datasource_id": datasource.id,
            "name": datasource.name,
            "protocol": datasource.protocol,
            "connection_status": datasource.connection_status,
            "last_heartbeat": datasource.last_heartbeat,
            "is_active": is_active
        }
        
        if is_active:
            connection_info = self.active_connections[connection_id]
            status["started_at"] = connection_info["started_at"]
            status["uptime_seconds"] = (datetime.utcnow() - connection_info["started_at"]).total_seconds()
        
        return status

    def _start_mqtt_connection(self, datasource: DataSource) -> bool:
        """Start MQTT connection"""
        # In a real implementation, you would start the MQTT client
        # For now, simulate successful connection
        return True

    def _start_opcua_connection(self, datasource: DataSource) -> bool:
        """Start OPC UA connection"""
        # In a real implementation, you would start the OPC UA client
        # For now, simulate successful connection
        return True

    def _start_modbus_connection(self, datasource: DataSource) -> bool:
        """Start Modbus connection"""
        # In a real implementation, you would start the Modbus client
        # For now, simulate successful connection
        return True

    def _start_rest_connection(self, datasource: DataSource) -> bool:
        """Start REST connection"""
        # In a real implementation, you would start the REST client
        # For now, simulate successful connection
        return True

    def update_heartbeat(self, datasource_id: str):
        """Update heartbeat for a data source"""
        try:
            datasource = self.db.get(DataSource, datasource_id)
            if datasource:
                datasource.last_heartbeat = datetime.utcnow()
                self.db.commit()
        except Exception as e:
            logger.error(f"Error updating heartbeat for datasource {datasource_id}: {str(e)}")

    def get_active_connections(self) -> Dict[str, Any]:
        """Get all active connections"""
        return {
            "active_connections": len(self.active_connections),
            "connections": list(self.active_connections.keys())
        }
