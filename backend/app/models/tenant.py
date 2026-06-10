import uuid
from datetime import datetime

from sqlalchemy import Boolean, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    twilio_phone: Mapped[str | None] = mapped_column(String(20), unique=True)
    greeting_message: Mapped[str] = mapped_column(
        Text,
        default="Hola, soy la recepcionista virtual del consultorio. "
        "¿Querés pedir un turno, cancelar un turno o hacer una consulta?",
    )
    business_hours: Mapped[dict] = mapped_column(JSONB, default=dict)
    address: Mapped[str | None] = mapped_column(Text)
    timezone: Mapped[str] = mapped_column(
        String(50), default="America/Argentina/Buenos_Aires"
    )
    ai_voice: Mapped[str] = mapped_column(String(20), default="alloy")
    ai_instructions: Mapped[str | None] = mapped_column(Text)
    transfer_phone: Mapped[str | None] = mapped_column(String(20))
    max_retries: Mapped[int] = mapped_column(default=2)
    settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

