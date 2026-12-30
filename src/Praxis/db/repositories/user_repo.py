from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from praxis.db.models import User, Tenant
from praxis.db.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):

    def __init__(self):
        super().__init__(User)
        
    def get_by_email(self, db: Session, email: str, tenant_id: str | None = None) -> User | None:
        """جلب مستخدم عن طريق البريد الإلكتروني (مع فلتر tenant)."""
        stmt = select(User).where(User.email == email)
        if tenant_id is not None:
            stmt = stmt.where(User.tenant_id == tenant_id)
        
        return db.scalar(stmt)
    
    def get_by_username(self, db: Session, username: str, tenant_id: str | None = None) -> User | None:
        """جلب مستخدم عن طريق اسم المستخدم (مع فلتر tenant)."""
        stmt = select(User).where(User.username == username)
        
        if tenant_id is not None:
            stmt = stmt.where(User.tenant_id == tenant_id)
        
        return db.scalar(stmt)

    def create_with_tenant(self, db: Session, user_data: dict[str, Any], tenant_data: dict[str, Any]) -> User:
        """
        إنشاء مستخدم ومؤسسة جديدة في عملية واحدة (Transaction).
        مفيد جداً لعملية التسجيل (Registration).
        """
        tenant = Tenant(**tenant_data)
        db.add(tenant)
        db.flush()
        
        user_data["tenant_id"] = tenant.id
        user = User(**user_data)
        db.add(user)
        # db.commit()
        db.refresh(user)
        return user



class TenantRepository(BaseRepository[Tenant]):
    """مستودع مخصص لإدارة بيانات المؤسسات."""

    def __init__(self):
        super().__init__(Tenant)

    def get_by_name(self, db: Session, name: str) -> Tenant | None:
        """جلب مؤسسة عن طريق الاسم."""
        stmt = select(Tenant).where(Tenant.name == name)
        return db.scalar(stmt)