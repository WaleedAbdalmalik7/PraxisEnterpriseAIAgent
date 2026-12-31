from typing import Any
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from praxis.db.models import User, Tenant
from praxis.db.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """مستودع مخصص لإدارة بيانات المستخدمين."""

    def __init__(self):
        super().__init__(User)

    def get_by_email(self, db: Session, email: str, tenant_id: uuid.UUID | str | None = None) -> User | None:
        """جلب مستخدم عن طريق البريد الإلكتروني."""
        stmt = select(User).where(User.email == email)
        if tenant_id is not None:
            stmt = stmt.where(User.tenant_id == tenant_id)
        return db.scalar(stmt)

    def get_by_full_name(self, db: Session, full_name: str, tenant_id: uuid.UUID | str | None = None) -> User | None:
        """جلب مستخدم عن طريق الاسم الكامل (بديلاً عن username)."""
        stmt = select(User).where(User.full_name == full_name)
        if tenant_id is not None:
            stmt = stmt.where(User.tenant_id == tenant_id)
        return db.scalar(stmt)

    def create_with_tenant(
        self, 
        db: Session, 
        user_data: dict[str, Any], 
        tenant_data: dict[str, Any]
    ) -> User:
        """إنشاء مستخدم ومؤسسة جديدة في عملية واحدة."""
        tenant = Tenant(**tenant_data)
        db.add(tenant)
        db.flush()  # للحصول على tenant.id

        user_data["tenant_id"] = tenant.id
        user = User(**user_data)
        db.add(user)
        db.flush()
        
        return user


class TenantRepository(BaseRepository[Tenant]):
    """مستودع مخصص لإدارة بيانات المؤسسات."""

    def __init__(self):
        super().__init__(Tenant)

    def get_by_name(self, db: Session, name: str) -> Tenant | None:
        """جلب مؤسسة عن طريق الاسم."""
        stmt = select(Tenant).where(Tenant.name == name)
        return db.scalar(stmt)
    
    def get_by_slug(self, db: Session, slug: str) -> Tenant | None:
        """جلب مؤسسة عن طريق الـ slug."""
        stmt = select(Tenant).where(Tenant.slug == slug)
        return db.scalar(stmt)