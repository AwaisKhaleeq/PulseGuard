from sqlalchemy import Column, String, Boolean, DateTime, text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import Base

class Role(Base):
    __tablename__ = "roles"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    name = Column(String(64), nullable=False, unique=True)  # Werker, Schichtleiter, QS, Datenwissenschaft, Admin
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, server_default=text('true'))
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))

class Permission(Base):
    __tablename__ = "permissions"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    name = Column(String(64), nullable=False, unique=True)  # dashboard_view, tickets_create, alarms_acknowledge, etc.
    description = Column(String(255), nullable=True)
    resource = Column(String(64), nullable=False)  # dashboard, tickets, alarms, machines, etc.
    action = Column(String(32), nullable=False)  # view, create, update, delete, acknowledge, etc.
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))

class RolePermission(Base):
    __tablename__ = "role_permissions"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    role_id = Column(UUID(as_uuid=True), ForeignKey('roles.id', ondelete='CASCADE'), nullable=False)
    permission_id = Column(UUID(as_uuid=True), ForeignKey('permissions.id', ondelete='CASCADE'), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))

    # Relationships
    role = relationship("Role")
    permission = relationship("Permission")

class UserRole(Base):
    __tablename__ = "user_roles"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    role_id = Column(UUID(as_uuid=True), ForeignKey('roles.id', ondelete='CASCADE'), nullable=False)
    assigned_by = Column(String(255), nullable=True)  # User who assigned this role
    assigned_at = Column(DateTime(timezone=True), server_default=text('now()'))
    is_active = Column(Boolean, server_default=text('true'))
    expires_at = Column(DateTime(timezone=True), nullable=True)  # Optional role expiration

    # Relationships
    user = relationship("User")
    role = relationship("Role")

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    session_token = Column(String(512), nullable=False, unique=True)
    device_info = Column(String(255), nullable=True)  # Browser, device type, etc.
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    location = Column(String(255), nullable=True)  # Geographic location
    user_agent = Column(String(512), nullable=True)
    is_active = Column(Boolean, server_default=text('true'))
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    last_activity = Column(DateTime(timezone=True), server_default=text('now()'))
    expires_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User")

class SecurityPolicy(Base):
    __tablename__ = "security_policies"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    policy_name = Column(String(64), nullable=False, unique=True)
    policy_value = Column(String(255), nullable=False)
    description = Column(String(255), nullable=True)
    is_enabled = Column(Boolean, server_default=text('true'))
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    updated_at = Column(DateTime(timezone=True), server_default=text('now()'))

class IPAllowlist(Base):
    __tablename__ = "ip_allowlist"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text('uuid_generate_v4()'))
    ip_address = Column(String(45), nullable=False)  # IPv4 or IPv6
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, server_default=text('true'))
    created_at = Column(DateTime(timezone=True), server_default=text('now()'))
    created_by = Column(String(255), nullable=True)
