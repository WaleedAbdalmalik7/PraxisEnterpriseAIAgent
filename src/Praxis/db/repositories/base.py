from typing import Any, Generic, Type, TypeVar

from sqlalchemy import select, delete as sa_delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from praxis.core.exceptions import DatabaseError, ResourceNotFoundError

ModelType = TypeVar("ModelType")


PROTECTED_FIELDS = frozenset(
    {
        "id",
        "tenant_id",
        "created_at",
        "updated_at",
    }
)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(
        self, db: Session, id: Any, tenant_id: str | None = None
    ) -> ModelType | None:

        stmt = select(self.model).where(self.model.id == id)

        if tenant_id is not None and hasattr(self.model, "tenant_id"):
            stmt = stmt.where(self.model.tenant_id == tenant_id)

        try:
            result = db.execute(stmt).scalar_one_or_none()
            return result
        except SQLAlchemyError as e:
            raise DatabaseError(f"فشل في جلب السجل: {e}")

    def get_or_raise(
        self, db: Session, id: Any, tenant_id: str | None = None
    ) -> ModelType:
        """جلب سجل أو رفع ResourceNotFoundError."""
        obj = self.get(db, id, tenant_id)
        if obj is None:
            raise ResourceNotFoundError(self.model.__name__, str(id))
        return obj

    def get_multi(
        self,
        db: Session,
        tenant_id: str | None = None,
        skip: int = 0,
        limit: int = 100,
        order_by: Any | None = None,
    ) -> list[ModelType]:

        stmt = select(self.model)

        if tenant_id is not None and hasattr(self.model, "tenant_id"):
            stmt = stmt.where(self.model.tenant_id == tenant_id)
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        elif hasattr(self.model, "id"):
            stmt = stmt.order_by(self.model.id)

        stmt = stmt.offset(skip).limit(limit)

        try:
            return list(db.scalars(stmt).all())
        except SQLAlchemyError as e:
            raise DatabaseError(f"فشل في جلب السجلات: {e}")

    def create(self, db: Session, obj_in: dict[str, Any]) -> ModelType:

        try:
            db_obj = self.model(**obj_in)
            db.add(db_obj)
            db.flush()
            return db_obj
        except SQLAlchemyError as e:
            db.rollback()
            raise DatabaseError(f"فشل في إنشاء السجل: {e}")

    def update(
        self,
        db: Session,
        db_obj: ModelType,
        obj_in: dict[str, Any],
        allowed_fields: set[str] | None = None,
    ) -> ModelType:

        try:
            for field, value in obj_in.items():
                if field in PROTECTED_FIELDS:
                    continue

                if allowed_fields is not None and field not in allowed_fields:
                    continue

                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)

            db.flush()
            return db_obj
        except SQLAlchemyError as e:
            db.rollback()
            raise DatabaseError(f"فشل في تحديث السجل: {e}")

    def delete(
        self,
        db: Session,
        id: Any,
        tenant_id: str | None = None,
    ) -> bool:

        try:

            obj = self.get(db, id, tenant_id)
            if obj is None:
                return False

            # ثانياً: احذف
            db.delete(obj)
            db.flush()
            return True
        except SQLAlchemyError as e:
            db.rollback()
            raise DatabaseError(f"فشل في حذف السجل: {e}")

    def count(
        self,
        db: Session,
        tenant_id: str | None = None,
    ) -> int:

        from sqlalchemy import func

        stmt = select(func.count()).select_from(self.model)

        if tenant_id is not None and hasattr(self.model, "tenant_id"):
            stmt = stmt.where(self.model.tenant_id == tenant_id)

        try:
            return db.scalar(stmt) or 0
        except SQLAlchemyError as e:
            raise DatabaseError(f"فشل في عد السجلات: {e}")
