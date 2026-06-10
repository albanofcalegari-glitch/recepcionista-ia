import uuid

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TenantMixin:
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False, index=True
    )


class TimestampMixin:
    created_at: Mapped[uuid.UUID] = mapped_column(
        server_default=func.now(),
    )
    updated_at: Mapped[uuid.UUID] = mapped_column(
        server_default=func.now(),
        onupdate=func.now(),
    )
