from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from ..storage import Store, get_store
from ..models import User
from ..schemas.dto import RegisterIn, TokenOut, UserOut
from ..utils.security import hash_password, verify_password, create_access_token
from ..utils.dependencies import current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, db: Store = Depends(get_store)):
    if data.role not in {"patient", "doctor", "pharmacy"}:
        raise HTTPException(400, "Invalid registration role")
    if db.first(User, email=data.email):
        raise HTTPException(409, "Email already registered")
    user = User(full_name=data.full_name, email=data.email,
                hashed_password=hash_password(data.password), role=data.role, is_active=data.role != "pharmacy")
    db.add(user); db.commit(); db.refresh(user)
    return user

@router.post("/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Store = Depends(get_store)):
    user = db.first(User, email=form.username)
    if not user or not user.is_active or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_access_token(str(user.id)), "user": user}

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
