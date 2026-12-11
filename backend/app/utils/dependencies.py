from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from ..storage import Store, get_store
from ..models import User
from .security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def current_user(token: str = Depends(oauth2_scheme), db: Store = Depends(get_store)) -> User:
    subject = decode_token(token)
    user = db.get(User, int(subject)) if subject and subject.isdigit() else None
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired credentials")
    return user

def require_roles(*roles):
    def checker(user: User = Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return checker
