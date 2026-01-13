from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Tenant Schemas
class TenantBase(BaseModel):
    name: str
    allowed_domains: List[str] = ["*"]
    ui_config: Optional[dict] = {}

class TenantCreate(TenantBase):
    pass

class TenantResponse(TenantBase):
    id: str
    api_key: str
    created_at: datetime

    class Config:
        from_attributes = True

# User Schemas
class UserResponse(BaseModel):
    id: str
    email: str
    role: str
    picture: Optional[str] = None
    tenant_id: Optional[str] = None

    class Config:
        from_attributes = True

# App Config Schemas
class AppConfigBase(BaseModel):
    app_type: str
    system_prompt: str
    llm_config: Optional[dict] = {}

class AppConfigCreate(AppConfigBase):
    pass

class AppConfigResponse(AppConfigBase):
    id: str
    tenant_id: str

    class Config:
        from_attributes = True

# Chat Schemas
class ChatInitRequest(BaseModel):
    app_type: str = "default"
    metadata: Optional[dict] = {}

class ChatInitResponse(BaseModel):
    conversation_id: str
    tenant_name: str
    app_type: str
    ui_config: Optional[dict] = {}

class MessageCreate(BaseModel):
    conversation_id: str
    content: str
    role: str = "user"

class UploadResponse(BaseModel):
    file_id: str
    filename: str
    extracted_text_preview: str

class StatsResponse(BaseModel):
    active_chats: int
    total_messages: int
    total_tenants: int = 0
