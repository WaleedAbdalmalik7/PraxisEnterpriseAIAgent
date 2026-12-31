"""
خدمة المصادقة (Authentication Service).
تحتوي على منطق الأعمال الخاص بتسجيل الدخول، التسجيل، وإنشاء الرموز.
"""
from datetime import timedelta
from typing import Any

from sqlalchemy.orm import Session

from praxis.core.auth import create_access_token, get_password_hash, verify_password
from praxis.core.config import get_settings
from praxis.core.exceptions import InvalidCredentialsError, UniqueConstraintError
from praxis.db.repositories.user_repo import UserRepository, TenantRepository


class AuthService:
    """خدمة إدارة المصادقة وتسجيل المستخدمين."""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository()
        self.tenant_repo = TenantRepository()
        self.settings = get_settings()

    # -----------------------------------------------------------------------
    # 1. تسجيل الدخول (Authentication)
    # -----------------------------------------------------------------------
    def authenticate_user(self, email: str, password: str) -> dict[str, Any]:
        """التحقق من بيانات الدخول وإنشاء Token."""
        user = self.user_repo.get_by_email(self.db, email)
            
        if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()
        
        access_token_expires = timedelta(minutes=self.settings.jwt_access_token_expire_minutes)
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "tenant_id": str(user.tenant_id),
                "email": user.email,
            },
            expires_delta=access_token_expires,
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": str(user.id),
            "full_name": user.full_name,  # ✅ تأكد أن هذا هو full_name وليس username
        }

    # -----------------------------------------------------------------------
    # 2. التسجيل (Registration)
    # -----------------------------------------------------------------------
    def register_new_organization(
        self, 
        full_name: str, 
        email: str, 
        password: str, 
        tenant_name: str
    ) -> dict[str, Any]:
        """تسجيل مؤسسة جديدة ومستخدمها الإداري الأول."""
        if self.user_repo.get_by_full_name(self.db, full_name):
            raise UniqueConstraintError("الاسم الكامل مستخدم بالفعل")
            
        if self.user_repo.get_by_email(self.db, email):
            raise UniqueConstraintError("البريد الإلكتروني مستخدم بالفعل")
            
        if self.tenant_repo.get_by_name(self.db, tenant_name):
            raise UniqueConstraintError("اسم المؤسسة مستخدم بالفعل")

        try:
            user_data = {
                "full_name": full_name,
                "email": email,
                "hashed_password": get_password_hash(password),
                "role": "admin",
                "is_active": True,
            }
            
            tenant_data = {
                "name": tenant_name,
                "slug": tenant_name.lower().replace(" ", "-"),
                "is_active": True,
            }

            user = self.user_repo.create_with_tenant(self.db, user_data, tenant_data)
            self.db.commit()
            self.db.refresh(user)

            access_token_expires = timedelta(minutes=self.settings.jwt_access_token_expire_minutes)
            access_token = create_access_token(
                data={
                    "sub": str(user.id),
                    "tenant_id": str(user.tenant_id),
                    "email": user.email,
                },
                expires_delta=access_token_expires,
            )

            return {
                "message": "تم التسجيل بنجاح",
                "access_token": access_token,
                "token_type": "bearer",
                "user_id": str(user.id),
                "full_name": user.full_name,  # ✅ تأكد أن هذا هو full_name
                "tenant_id": str(user.tenant_id),
            }

        except UniqueConstraintError:
            raise
        except Exception as e:
            self.db.rollback()
            raise UniqueConstraintError(f"فشل في التسجيل: {str(e)}")