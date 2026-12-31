from typing import Generator

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from praxis.core.config import get_settings
from praxis.core.exceptions import (
    InvalidTokenError,
    TokenExpiredError,
    ResourceNotFoundError,
)
from praxis.db.engine import get_session
from praxis.db.models import User, Tenant
from praxis.db.repositories.user_repo import UserRepository


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_db() -> Generator[Session, None, None]:
    with get_session() as db:
        yield db

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="تعذر التحقق من الهوية",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        user_id: str | None = payload.get("sub")
        tenant_id: str | None = payload.get("tenant_id")
        
        if user_id is None:
            raise InvalidTokenError("الرمز لا يحتوي على معرّف المستخدم")
        
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError()
    except jwt.InvalidTokenError:
        raise InvalidTokenError()

    user_repo = UserRepository()
    user = user_repo.get(db, id=user_id, tenant_id=tenant_id)
    
    if user is None:
        raise ResourceNotFoundError("User", user_id)
    return user

def get_current_tenant(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Tenant:

    from praxis.db.repositories.user_repo import TenantRepository
    
    tenant_repo = TenantRepository()
    tenant = tenant_repo.get(db, id=current_user.tenant_id)
    
    if tenant is None:
        raise ResourceNotFoundError("Tenant", str(current_user.tenant_id))
    
    return tenant