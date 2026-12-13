from __future__ import annotations
from contextlib import contextmanager
from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase,Session,sessionmaker
from praxis.core.config import get_settings


class Base(DeclarativeBase):
    pass
@lru_cache
def _get_engine():
    settings =get_settings()

    return create_engine(
        settings.database_url,
        echo=settings.app_debug,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30

    )
@lru_cache
def _get_session_factory():
    return sessionmaker(
        bind=_get_engine(),
        expire_on_commit=False
    )

@contextmanager
def get_session():
    session=_get_session_factory()()
    try:
        yield session
    finally:
        session.close()

def init_db() -> None:

    Base.metadata.create_all(_get_engine())