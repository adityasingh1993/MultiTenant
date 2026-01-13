from fastapi import Security, HTTPException, status, Header, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Tenant

# Header scheme
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_current_tenant(
    api_key: str = Security(api_key_header),
    db: Session = Depends(get_db),
    origin: str | None = Header(default=None),
    referer: str | None = Header(default=None)
) -> Tenant:
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials"
        )
    
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
    
    # Domain Whitelisting Check (if configured)
    # If allowed_domains is empty or ["*"], we allow all.
    allowed = tenant.allowed_domains
    if allowed and "*" not in allowed:
        # Check Origin or Referer
        # Origin is usually sent by browsers in CORS requests
        # Referer is sent in navigations or sometimes if Origin is missing
        # This is a strict check.
        
        request_domain = origin or referer
        if not request_domain:
             # If strict security is needed, we might block no-referer requests, 
             # but for now we might log it or block. Let's block to be safe if whitelisting is on.
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Origin/Referer missing"
             )
        
        # Simple string check (improvement: use regex or url parsing)
        domain_match = False
        for initial_domain in allowed:
            if initial_domain in request_domain: 
                domain_match = True
                break
        
        if not domain_match:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Domain not authorized"
            )

    return tenant

# User Auth Dependency
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from app.core.config import settings
from app.models.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user
