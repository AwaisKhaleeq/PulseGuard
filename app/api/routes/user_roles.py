from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
from datetime import datetime
from app.db import get_db
from app.models.user_role import Role, Permission, RolePermission, UserRole, UserSession, SecurityPolicy, IPAllowlist
from app.models.user import User
from app.schemas.user_role import (
    RoleCreate, RoleRead, RoleUpdate,
    PermissionCreate, PermissionRead,
    RolePermissionCreate, RolePermissionRead,
    UserRoleCreate, UserRoleRead, UserRoleUpdate,
    UserSessionRead,
    SecurityPolicyCreate, SecurityPolicyRead, SecurityPolicyUpdate,
    IPAllowlistCreate, IPAllowlistRead, IPAllowlistUpdate,
    UserWithRoles, RoleWithPermissions,
    BulkRoleAssignment, BulkPermissionAssignment
)
from app.auth.login import require_roles

router = APIRouter(prefix="/user-roles", tags=["user-roles"])

# Role management
@router.post("/roles", response_model=RoleRead)
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Create a new role"""
    existing_role = db.query(Role).filter(Role.name == payload.name).first()
    if existing_role:
        raise HTTPException(status_code=400, detail="Role with this name already exists")
    
    role = Role(**payload.model_dump())
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

@router.get("/roles", response_model=List[RoleRead])
def list_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """List all roles"""
    return db.query(Role).offset(skip).limit(limit).all()

@router.get("/roles/{role_id}", response_model=RoleWithPermissions)
def get_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """Get a role with its permissions"""
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    # Get permissions for this role
    role_permissions = db.query(RolePermission).filter(RolePermission.role_id == role_id).all()
    permissions = [rp.permission for rp in role_permissions]
    
    return RoleWithPermissions(
        id=role.id,
        name=role.name,
        description=role.description,
        is_active=role.is_active,
        permissions=permissions,
        created_at=role.created_at,
        updated_at=role.updated_at
    )

@router.put("/roles/{role_id}", response_model=RoleRead)
def update_role(
    role_id: UUID,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Update a role"""
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if payload.name and payload.name != role.name:
        existing_role = db.query(Role).filter(Role.name == payload.name).first()
        if existing_role:
            raise HTTPException(status_code=400, detail="Role with this name already exists")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(role, field, value)
    
    role.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(role)
    return role

@router.delete("/roles/{role_id}")
def delete_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Delete a role"""
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    db.delete(role)
    db.commit()
    return {"message": "Role deleted successfully"}

# Permission management
@router.post("/permissions", response_model=PermissionRead)
def create_permission(
    payload: PermissionCreate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Create a new permission"""
    existing_permission = db.query(Permission).filter(Permission.name == payload.name).first()
    if existing_permission:
        raise HTTPException(status_code=400, detail="Permission with this name already exists")
    
    permission = Permission(**payload.model_dump())
    db.add(permission)
    db.commit()
    db.refresh(permission)
    return permission

@router.get("/permissions", response_model=List[PermissionRead])
def list_permissions(
    resource: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """List all permissions"""
    query = db.query(Permission)
    if resource:
        query = query.filter(Permission.resource == resource)
    return query.offset(skip).limit(limit).all()

# Role-Permission management
@router.post("/role-permissions", response_model=RolePermissionRead)
def assign_permission_to_role(
    payload: RolePermissionCreate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Assign a permission to a role"""
    # Check if role exists
    role = db.get(Role, payload.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    # Check if permission exists
    permission = db.get(Permission, payload.permission_id)
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")
    
    # Check if assignment already exists
    existing = db.query(RolePermission).filter(
        RolePermission.role_id == payload.role_id,
        RolePermission.permission_id == payload.permission_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Permission already assigned to this role")
    
    role_permission = RolePermission(**payload.model_dump())
    db.add(role_permission)
    db.commit()
    db.refresh(role_permission)
    
    # Load relationships
    role_permission.role = role
    role_permission.permission = permission
    
    return role_permission

@router.delete("/role-permissions/{role_permission_id}")
def remove_permission_from_role(
    role_permission_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Remove a permission from a role"""
    role_permission = db.get(RolePermission, role_permission_id)
    if not role_permission:
        raise HTTPException(status_code=404, detail="Role permission not found")
    
    db.delete(role_permission)
    db.commit()
    return {"message": "Permission removed from role successfully"}

# User-Role management
@router.post("/user-roles", response_model=UserRoleRead)
def assign_role_to_user(
    payload: UserRoleCreate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Assign a role to a user"""
    # Check if user exists
    user_obj = db.get(User, payload.user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if role exists
    role = db.get(Role, payload.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    # Check if assignment already exists
    existing = db.query(UserRole).filter(
        UserRole.user_id == payload.user_id,
        UserRole.role_id == payload.role_id,
        UserRole.is_active == True
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already has this role")
    
    user_role = UserRole(**payload.model_dump())
    db.add(user_role)
    db.commit()
    db.refresh(user_role)
    
    # Load relationship
    user_role.role = role
    
    return user_role

@router.get("/users/{user_id}/roles", response_model=UserWithRoles)
def get_user_roles(
    user_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """Get all roles for a user"""
    user_obj = db.get(User, user_id)
    if not user_obj:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get active roles
    user_roles = db.query(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.is_active == True
    ).all()
    
    roles = [ur.role for ur in user_roles]
    
    # Get active sessions
    sessions = db.query(UserSession).filter(
        UserSession.user_id == user_id,
        UserSession.is_active == True
    ).all()
    
    return UserWithRoles(
        id=user_obj.id,
        email=user_obj.email,
        full_name=user_obj.full_name,
        is_active=user_obj.is_active,
        roles=roles,
        sessions=sessions,
        last_login=user_obj.last_login
    )

@router.put("/user-roles/{user_role_id}", response_model=UserRoleRead)
def update_user_role(
    user_role_id: UUID,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Update a user role assignment"""
    user_role = db.get(UserRole, user_role_id)
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user_role, field, value)
    
    db.commit()
    db.refresh(user_role)
    
    # Load relationship
    user_role.role = db.get(Role, user_role.role_id)
    
    return user_role

@router.delete("/user-roles/{user_role_id}")
def remove_role_from_user(
    user_role_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Remove a role from a user"""
    user_role = db.get(UserRole, user_role_id)
    if not user_role:
        raise HTTPException(status_code=404, detail="User role not found")
    
    db.delete(user_role)
    db.commit()
    return {"message": "Role removed from user successfully"}

# Bulk operations
@router.post("/bulk-assign-roles")
def bulk_assign_roles(
    payload: BulkRoleAssignment,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Assign a role to multiple users"""
    # Check if role exists
    role = db.get(Role, payload.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    assigned_count = 0
    for user_id in payload.user_ids:
        # Check if user exists
        user_obj = db.get(User, user_id)
        if not user_obj:
            continue
        
        # Check if assignment already exists
        existing = db.query(UserRole).filter(
            UserRole.user_id == user_id,
            UserRole.role_id == payload.role_id,
            UserRole.is_active == True
        ).first()
        if existing:
            continue
        
        user_role = UserRole(
            user_id=user_id,
            role_id=payload.role_id,
            assigned_by=payload.assigned_by,
            expires_at=payload.expires_at
        )
        db.add(user_role)
        assigned_count += 1
    
    db.commit()
    return {"message": f"Role assigned to {assigned_count} users successfully"}

# Security policies
@router.get("/security-policies", response_model=List[SecurityPolicyRead])
def list_security_policies(
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """List all security policies"""
    return db.query(SecurityPolicy).all()

@router.put("/security-policies/{policy_id}", response_model=SecurityPolicyRead)
def update_security_policy(
    policy_id: UUID,
    payload: SecurityPolicyUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Update a security policy"""
    policy = db.get(SecurityPolicy, policy_id)
    if not policy:
        raise HTTPException(status_code=404, detail="Security policy not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)
    
    policy.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(policy)
    return policy

# IP Allowlist
@router.get("/ip-allowlist", response_model=List[IPAllowlistRead])
def list_ip_allowlist(
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin', 'operator', 'viewer'))
):
    """List all IP addresses in allowlist"""
    return db.query(IPAllowlist).filter(IPAllowlist.is_active == True).all()

@router.post("/ip-allowlist", response_model=IPAllowlistRead)
def add_ip_to_allowlist(
    payload: IPAllowlistCreate,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Add an IP address to allowlist"""
    existing = db.query(IPAllowlist).filter(IPAllowlist.ip_address == payload.ip_address).first()
    if existing:
        raise HTTPException(status_code=400, detail="IP address already in allowlist")
    
    ip_entry = IPAllowlist(**payload.model_dump())
    db.add(ip_entry)
    db.commit()
    db.refresh(ip_entry)
    return ip_entry

@router.delete("/ip-allowlist/{ip_id}")
def remove_ip_from_allowlist(
    ip_id: UUID,
    db: Session = Depends(get_db),
    user=Depends(require_roles('admin'))
):
    """Remove an IP address from allowlist"""
    ip_entry = db.get(IPAllowlist, ip_id)
    if not ip_entry:
        raise HTTPException(status_code=404, detail="IP address not found in allowlist")
    
    db.delete(ip_entry)
    db.commit()
    return {"message": "IP address removed from allowlist successfully"}
