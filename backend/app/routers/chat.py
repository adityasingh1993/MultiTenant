from fastapi import APIRouter, Depends, HTTPException, WebSocket, UploadFile, File, Form, WebSocketDisconnect, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.deps import get_current_tenant
from app.models.models import Tenant, Conversation, Message, ApplicationConfig
from app.schemas import schemas
from app.services import file_service
import uuid

router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)

# Active connections manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, conversation_id: str):
        await websocket.accept()
        self.active_connections[conversation_id] = websocket

    def disconnect(self, conversation_id: str):
        if conversation_id in self.active_connections:
            del self.active_connections[conversation_id]

    async def send_message(self, message: str, conversation_id: str):
        if conversation_id in self.active_connections:
            await self.active_connections[conversation_id].send_text(message)

manager = ConnectionManager()


@router.post("/init", response_model=schemas.ChatInitResponse)
def init_chat(
    request: schemas.ChatInitRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    # Find App Config ?? Or just record the type
    # Ideally checking if app_type exists in tenant config, but optional
    
    conversation = Conversation(
        tenant_id=tenant.id,
        app_type=request.app_type
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    return schemas.ChatInitResponse(
        conversation_id=conversation.id,
        tenant_name=tenant.name,
        app_type=conversation.app_type,
        ui_config=tenant.ui_config
    )

@router.post("/upload", response_model=schemas.UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    conversation_id: str = Form(...),
    db: Session = Depends(get_db)
):
    # Note: Authorization is tricky here if we just use Form data. 
    # Ideally we validate the conversation belongs to a valid session or requiring API Key header too.
    # For now assuming API Key header is sent by the widget with the upload request.
    
    path = file_service.save_upload_file(file)
    content_type = file.content_type or "application/octet-stream"
    extracted_text = file_service.process_file_content(path, content_type)
    
    # Store this context in the DB?? 
    # For this MVP, we will treat it as a "System" message or "User" context message injection.
    
    msg = Message(
        conversation_id=conversation_id,
        role="system", # Or user hidden
        content=f"User uploaded file: {file.filename}\nContext:\n{extracted_text}"
    )
    db.add(msg)
    db.commit()
    
    return schemas.UploadResponse(
        file_id=path.name,
        filename=file.filename,
        extracted_text_preview=extracted_text[:100] + "..."
    )



@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    conversation_id: str, 
    api_key: str = None, # Require api_key in query param
    db: Session = Depends(get_db)
):
    # 1. Validate API Key
    if not api_key:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if not tenant:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(websocket, conversation_id)
    
    # 2. Verify Conversation Ownership & Integrity
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    
    if not conversation:
        # If conversation doesn't exist, we should probably close, 
        # as /init should have been called first.
        # But for robustness, we might allow if we were auto-creating (but we aren't).
        await manager.disconnect(conversation_id)
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
        
    if conversation.tenant_id != tenant.id:
        # Security Violation: Tenant A trying to access Tenant B's chat
        await manager.disconnect(conversation_id)
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    app_type = conversation.app_type
    tenant_id = conversation.tenant_id

    try:
        while True:
            data = await websocket.receive_text()
            
            # 1. Save User Message
            user_msg = Message(conversation_id=conversation_id, role="user", content=data)
            db.add(user_msg)
            db.commit()
            
            # 2. Process via MCP Agent Service
            # We pass implicit history (just this session for now, or we could load previous)
            # The agent service will handle the tool calling.
            
            # Notify user acting is happening (optional, but good UX)
            # await manager.send_message("Thinking...", conversation_id)
            

            from app.services.agent_service import agent_service
            
            # Fetch History (Last 10 messages)
            # We want them in chronological order
            history_objs = db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.timestamp.desc()).limit(10).all()
            
            # Reverse back to chronological
            history_objs.reverse()
            
            history = [{"role": m.role, "content": m.content} for m in history_objs]

            # Detect if message contains image or if client sent separate image event
            # For now, we assume text-only or "uploaded file" notifications in text.
            images = [] 
            
            response_text = await agent_service.process_message(
                tenant_id=tenant_id, 
                app_type=app_type, 
                user_message=data, 
                conversation_history=history,
                images=images
            )
            
            # 3. Save Assistant Message
            bot_msg = Message(conversation_id=conversation_id, role="assistant", content=response_text)
            db.add(bot_msg)
            db.commit()
            
            await manager.send_message(response_text, conversation_id)
            
    except WebSocketDisconnect:
        manager.disconnect(conversation_id)

@router.post("/message")
def send_message_rest(
    message: schemas.MessageCreate,
    db: Session = Depends(get_db)
):
    # 1. Save User Message
    user_msg = Message(conversation_id=message.conversation_id, role="user", content=message.content)
    db.add(user_msg)
    db.commit()

    # 2. Process / Logic (Echo for now)
    response_text = f"Received: {message.content}. (Agent Logic Pending)"

    # 3. Save Assistant Message
    bot_msg = Message(conversation_id=message.conversation_id, role="assistant", content=response_text)
    db.add(bot_msg)
    db.commit()
    
    # Broadcast to WS if connected (so UI updates if open)
    # We can't await here easily if not async, but we can try-except or make this async
    # For simplicity, we skip broadcasting in this sync endpoint or make it async.
    # Let's make it async to use the manager.
    
    return {"role": "assistant", "content": response_text}

