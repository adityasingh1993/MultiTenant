from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.config import Config
from starlette.requests import Request
from starlette.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth, OAuthError
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.config import settings
from app.models.models import User, Tenant
from app.schemas import schemas
from jose import jwt
from datetime import datetime, timedelta
from app.core import deps

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

# Initialize OAuth
oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.get("/login")
async def login(request: Request):
    # Determine redirect URI (should match Google Console)
    # Force localhost to avoid 127.0.0.1 mismatch with Google Console
    redirect_uri = "http://localhost:8000/auth/callback" 
    print(f"DEBUG: Initiating Login. Redirect URI: {redirect_uri}")
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/callback")
async def auth_via_google(request: Request, db: Session = Depends(get_db)):
    print("DEBUG: Callback received")
    try:
        token = await oauth.google.authorize_access_token(request)
        print(f"DEBUG: Token received: {token.get('access_token')[:10]}...")
    except OAuthError as error:
        print(f"DEBUG: OAuth Error: {error.error}")
        raise HTTPException(status_code=401, detail=f"Auth Failed: {error.error}")
        
    user_info = token.get('userinfo')
    if not user_info:
         # Depending on authlib version might need to parse id_token
         user_info = await oauth.google.parse_id_token(request, token)
    
    if not user_info:
        raise HTTPException(status_code=400, detail="Could not retrieve user info")

    # 1. Find or Create User
    user = db.query(User).filter(User.email == user_info['email']).first()
    if not user:
        # Check if first user? Make Admin?
        # For now, default to "tenant" role. User needs to be linked to a Tenant eventually.
        # We can create a default tenant if new user? 
        # Or Just create the user and let them "Create Organization" in dashboard.
        
        user = User(
            email=user_info['email'],
            picture=user_info.get('picture'),
            role="tenant" # Default
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # 2. Issue JWT
    access_token = create_access_token(data={"sub": user.email, "role": user.role, "user_id": user.id})
    
    # 3. Redirect to Frontend Dashboard with Token
    # Assuming Frontend is at localhost:5173/dashboard
    # Pass token in query param or fragment??
    # Fragment is safer: /dashboard#token=...
    frontend_url = "http://localhost:5173/dashboard"
    return RedirectResponse(url=f"{frontend_url}?token={access_token}")

@router.get("/me", response_model=schemas.UserResponse)
async def get_current_user_info(current_user: User = Depends(deps.get_current_user)):
    return current_user

@router.get("/dev-login")
async def dev_login(db: Session = Depends(get_db)):
    """Bypasses Google Auth for local development"""
    email = "dev@example.com"
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            picture="https://api.dicebear.com/7.x/avataaars/svg?seed=dev",
            role="admin"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    access_token = create_access_token(data={"sub": user.email, "role": user.role, "user_id": user.id})
    
    frontend_url = "http://localhost:5173/dashboard"
    return RedirectResponse(url=f"{frontend_url}?token={access_token}")
