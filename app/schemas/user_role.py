from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

# Role schemas
class RoleBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = True

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=64)
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None

class RoleRead(RoleBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

# Permission schemas
class PermissionBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    description: Optional[str] = Field(None, max_length=255)
    resource: str = Field(..., min_length=1, max_length=64)
    action: str = Field(..., min_length=1, max_length=32)

class PermissionCreate(PermissionBase):
    pass

class PermissionRead(PermissionBase):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}

# Role-Permission schemas
class RolePermissionCreate(BaseModel):
    role_id: UUID
    permission_id: UUID

class RolePermissionRead(BaseModel):
    id: UUID
    role_id: UUID
    permission_id: UUID
    created_at: datetime
    role: RoleRead
    permission: PermissionRead

    model_config = {"from_attributes": True}

# User-Role schemas
class UserRoleBase(BaseModel):
    user_id: UUID
    role_id: UUID
    assigned_by: Optional[str] = Field(None, max_length=255)
    expires_at: Optional[datetime] = None

class UserRoleCreate(UserRoleBase):
    pass

class UserRoleUpdate(BaseModel):
    is_active: Optional[bool] = None
    expires_at: Optional[datetime] = None

class UserRoleRead(UserRoleBase):
    id: UUID
    assigned_at: datetime
    is_active: bool
    role: RoleRead

    model_config = {"from_attributes": True}

# User Session schemas
class UserSessionBase(BaseModel):
    user_id: UUID
    device_info: Optional[str] = Field(None, max_length=255)
    ip_address: Optional[str] = Field(None, max_length=45)
    location: Optional[str] = Field(None, max_length=255)
    user_agent: Optional[str] = Field(None, max_length=512)
    expires_at: Optional[datetime] = None

class UserSessionCreate(UserSessionBase):
    session_token: str = Field(..., min_length=1, max_length=512)

class UserSessionRead(UserSessionBase):
    id: UUID
    session_token: str
    is_active: bool
    created_at: datetime
    last_activity: datetime

    model_config = {"from_attributes": True}

# Security Policy schemas
class SecurityPolicyBase(BaseModel):
    policy_name: str = Field(..., min_length=1, max_length=64)
    policy_value: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=255)
    is_enabled: Optional[bool] = True

class SecurityPolicyCreate(SecurityPolicyBase):
    pass

class SecurityPolicyUpdate(BaseModel):
    policy_name: Optional[str] = Field(None, min_length=1, max_length=64)
    policy_value: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=255)
    is_enabled: Optional[bool] = None

class SecurityPolicyRead(SecurityPolicyBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

# IP Allowlist schemas
class IPAllowlistBase(BaseModel):
    ip_address: str = Field(..., min_length=1, max_length=45)
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = True
    created_by: Optional[str] = Field(None, max_length=255)

class IPAllowlistCreate(IPAllowlistBase):
    pass

class IPAllowlistUpdate(BaseModel):
    ip_address: Optional[str] = Field(None, min_length=1, max_length=45)
    description: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None

class IPAllowlistRead(IPAllowlistBase):
    id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}

# User with roles schema
class UserWithRoles(BaseModel):
    id: UUID
    email: str
    full_name: Optional[str] = None
    is_active: bool
    roles: List[RoleRead] = []
    sessions: List[UserSessionRead] = []
    last_login: Optional[datetime] = None

    model_config = {"from_attributes": True}

# Role with permissions schema
class RoleWithPermissions(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    is_active: bool
    permissions: List[PermissionRead] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

# Bulk operations
class BulkRoleAssignment(BaseModel):
    user_ids: List[UUID] = Field(..., min_items=1)
    role_id: UUID
    assigned_by: str = Field(..., min_length=1, max_length=255)
    expires_at: Optional[datetime] = None

class BulkPermissionAssignment(BaseModel):
    role_ids: List[UUID] = Field(..., min_items=1)
    permission_id: UUID
