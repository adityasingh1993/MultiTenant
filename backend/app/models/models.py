from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.db.session import Base

def generate_uuid():
    return str(uuid.uuid4())

class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, index=True)
    api_key = Column(String, unique=True, index=True) # The key they put in the widget
    allowed_domains = Column(JSON, default=list) # CORS restriction
    ui_config = Column(JSON, default=dict) # {"title": "Bot", "primary_color": "#000000", ...}
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    apps = relationship("ApplicationConfig", back_populates="tenant")
    users = relationship("User", back_populates="tenant") # Users belonging to this tenant

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    role = Column(String, default="tenant") # "admin" or "tenant"
    picture = Column(String, nullable=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=True) 
    # Super Admins might have null tenant_id or a special system tenant
    
    tenant = relationship("Tenant", back_populates="users")


class ApplicationConfig(Base):
    __tablename__ = "application_configs"

    id = Column(String, primary_key=True, default=generate_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"))
    app_type = Column(String, index=True) # e.g. "sales", "support"
    
    # Logic Configuration
    system_prompt = Column(Text)
    llm_config = Column(JSON, default=dict) # e.g. {"model": "gpt-4", "temperature": 0.7}
    
    tenant = relationship("Tenant", back_populates="apps")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=generate_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"))
    app_type = Column(String) # Snapshot of what app type this was started for
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    
    messages = relationship("Message", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True, default=generate_uuid)
    conversation_id = Column(String, ForeignKey("conversations.id"))
    role = Column(String) # "user", "assistant", "system"
    content = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    conversation = relationship("Conversation", back_populates="messages")
