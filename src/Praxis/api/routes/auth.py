from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from praxis.api.schemas.auth import UserLogin, UserRegister, TokenResponse, UserResponse
from praxis.api.deps import get_db, get_current_user
from praxis.services.auth_service import AuthService
from praxis.db.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse, summary="تسجيل الدخول")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    التحقق من بيانات الدخول وإرجاع رمز JWT باستخدام البريد الإلكتروني.
    """
    auth_service = AuthService(db)
    try:
        return auth_service.authenticate_user(
            email=login_data.email,       # <-- الآن واضح ومطابق للـ Schema
            password=login_data.password
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
        
@router.post(
    "/register", 
    response_model=TokenResponse, 
    status_code=status.HTTP_201_CREATED, 
    summary="تسجيل مؤسسة ومستخدم جديد"
)
def register(register_data: UserRegister, db: Session = Depends(get_db)):
    """
    إنشاء مؤسسة جديدة ومستخدم إداري لها، وإرجاع رمز JWT.
    """
    auth_service = AuthService(db)
    try:
        return auth_service.register_new_organization(
            full_name=register_data.full_name,  # <-- مطابق للـ Schema والـ Model
            email=register_data.email,
            password=register_data.password,
            tenant_name=register_data.tenant_name
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
@router.get("/me", response_model=UserResponse, summary="معلومات المستخدم الحالي")
def get_me(current_user: User = Depends(get_current_user)):
    """
    إرجاع معلومات المستخدم الحالي بناءً على الـ Token.
    """
    return {
        "id": str(current_user.id),
        "full_name": current_user.full_name,  # <-- تصحيح: استخدام full_name بدلاً من username
        "email": current_user.email,
        "tenant_id": str(current_user.tenant_id),
    }