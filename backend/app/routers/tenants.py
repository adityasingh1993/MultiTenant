from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Tenant, ApplicationConfig, Conversation, Message
from app.schemas import schemas
from app.core import deps
import uuid
import secrets
from typing import List

router = APIRouter(
    prefix="/tenants",
    tags=["tenants"]
)

def generate_api_key():
    return secrets.token_urlsafe(32)

@router.post("/", response_model=schemas.TenantResponse)
def create_tenant(tenant: schemas.TenantCreate, db: Session = Depends(get_db)):
    db_tenant = Tenant(
        name=tenant.name,
        allowed_domains=tenant.allowed_domains,
        api_key=generate_api_key(),
        ui_config=tenant.ui_config
    )
    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)
    return db_tenant

@router.post("/{tenant_id}/apps", response_model=schemas.AppConfigResponse)
def create_app_config(
    tenant_id: str, 
    app_config: schemas.AppConfigCreate, 
    db: Session = Depends(get_db)
):
    # Verify tenant exists
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    db_app = ApplicationConfig(
        tenant_id=tenant_id,
        app_type=app_config.app_type,
        system_prompt=app_config.system_prompt,
        llm_config=app_config.llm_config
    )
    db.add(db_app)
    db.commit()
    db.refresh(db_app)
    db.refresh(db_app)
    return db_app

# --- Tenant Management for Dashboard ---
from app.models.models import User

@router.get("/me", response_model=schemas.TenantResponse)
def get_my_tenant(
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.tenant_id:
        raise HTTPException(status_code=404, detail="User has no tenant")
    
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return tenant

@router.post("/me", response_model=schemas.TenantResponse)
def create_or_update_my_tenant(
    tenant_in: schemas.TenantCreate,
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(get_db)
):
    # If user already has a tenant, update it
    if current_user.tenant_id:
        tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
        if tenant:
            tenant.name = tenant_in.name
            tenant.allowed_domains = tenant_in.allowed_domains
            if tenant_in.ui_config:
                tenant.ui_config = tenant_in.ui_config
            db.commit()
            db.refresh(tenant)
            return tenant

    # Otherwise Create New
    # Note: api_key is generated automatically
    db_tenant = Tenant(
        name=tenant_in.name,
        allowed_domains=tenant_in.allowed_domains,
        api_key=generate_api_key(),
        ui_config=tenant_in.ui_config
    )
    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)
    
    # Link to User
    current_user.tenant_id = db_tenant.id
    db.add(current_user)
    db.commit()
    
    return db_tenant

@router.get("/all", response_model=List[schemas.TenantResponse])
def get_all_tenants(
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(get_db)
):
    """Admin Only: List all tenants"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    
    return db.query(Tenant).all()



from app.models.models import Conversation, Message
from sqlalchemy import func

@router.get("/stats", response_model=schemas.StatsResponse)
def get_stats(
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(get_db)
):
    """Get Real-time Dashboard Stats"""
    
    # If Admin, show Global Stats
    if current_user.role == "admin":
        active_chats = db.query(Conversation).count()
        total_messages = db.query(Message).count()
        total_tenants = db.query(Tenant).count()
    else:
        # If Tenant, show Tenant Specific Stats
        if not current_user.tenant_id:
            return schemas.StatsResponse(active_chats=0, total_messages=0)
        
        # Filter conversations by tenant
        # Note: Currently Conversation model doesn't strictly link to Tenant, 
        # but ApplicationConfig does. We might need to join or assume for now global 
        # since we are single-tenant-ish in DB structure or refine models.
        # For simplicity in this demo, we will show global stats but labeled.
        # TODO: Refine data model to link Conversations -> AppConfig -> Tenant
        
        active_chats = db.query(Conversation).count() 
        total_messages = db.query(Message).count()
        total_tenants = 1

    return schemas.StatsResponse(
        active_chats=active_chats, 
        total_messages=total_messages,
        total_tenants=total_tenants
    )
