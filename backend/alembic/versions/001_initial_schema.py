"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-10
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(100), unique=True, nullable=False),
        sa.Column("twilio_phone", sa.String(20), unique=True),
        sa.Column("greeting_message", sa.Text),
        sa.Column("business_hours", postgresql.JSONB, server_default="{}"),
        sa.Column("address", sa.Text),
        sa.Column("timezone", sa.String(50), server_default="America/Argentina/Buenos_Aires"),
        sa.Column("ai_voice", sa.String(20), server_default="alloy"),
        sa.Column("ai_instructions", sa.Text),
        sa.Column("transfer_phone", sa.String(20)),
        sa.Column("max_retries", sa.SmallInteger, server_default="2"),
        sa.Column("settings", postgresql.JSONB, server_default="{}"),
        sa.Column("is_active", sa.Boolean, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "specialties",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.String(500)),
        sa.Column("preparation_notes", sa.String(1000)),
        sa.Column("default_duration_minutes", sa.SmallInteger, server_default="30"),
        sa.Column("is_active", sa.Boolean, server_default="true"),
    )
    op.create_index("idx_specialties_tenant", "specialties", ["tenant_id"])

    op.create_table(
        "doctors",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("license_number", sa.String(50)),
        sa.Column("phone", sa.String(50)),
        sa.Column("is_active", sa.Boolean, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_doctors_tenant", "doctors", ["tenant_id"])

    op.create_table(
        "doctor_specialties",
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("specialty_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("specialties.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "schedules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day_of_week", sa.SmallInteger, nullable=False),
        sa.Column("start_time", sa.Time, nullable=False),
        sa.Column("end_time", sa.Time, nullable=False),
        sa.Column("slot_duration_minutes", sa.SmallInteger, server_default="30"),
        sa.Column("is_active", sa.Boolean, server_default="true"),
    )
    op.create_index("idx_schedules_doctor_day", "schedules", ["doctor_id", "day_of_week"])

    op.create_table(
        "schedule_exceptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("exception_date", sa.Date, nullable=False),
        sa.Column("is_available", sa.Boolean, server_default="false"),
        sa.Column("start_time", sa.Time),
        sa.Column("end_time", sa.Time),
        sa.Column("reason", sa.String(255)),
    )
    op.create_unique_constraint("uq_schedule_exc_doctor_date", "schedule_exceptions", ["doctor_id", "exception_date"])

    op.create_table(
        "insurance_plans",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(50)),
        sa.Column("is_active", sa.Boolean, server_default="true"),
    )
    op.create_index("idx_insurance_plans_tenant", "insurance_plans", ["tenant_id"])

    op.create_table(
        "patients",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("phone", sa.String(50)),
        sa.Column("email", sa.String(255)),
        sa.Column("dni", sa.String(20)),
        sa.Column("date_of_birth", sa.Date),
        sa.Column("insurance_plan_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("insurance_plans.id")),
        sa.Column("insurance_number", sa.String(100)),
        sa.Column("notes", sa.String(1000)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_patients_tenant_phone", "patients", ["tenant_id", "phone"])
    op.create_index("idx_patients_tenant_dni", "patients", ["tenant_id", "dni"])

    op.create_table(
        "calls",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True),
        sa.Column("twilio_call_sid", sa.String(100), unique=True),
        sa.Column("caller_phone", sa.String(50)),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id")),
        sa.Column("direction", sa.String(10), server_default="inbound"),
        sa.Column("status", sa.String(20), server_default="ringing"),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.Column("duration_seconds", sa.Integer),
        sa.Column("primary_intent", sa.String(50)),
        sa.Column("resolution", sa.String(20)),
        sa.Column("ai_model", sa.String(50)),
        sa.Column("tokens_input", sa.Integer, server_default="0"),
        sa.Column("tokens_output", sa.Integer, server_default="0"),
        sa.Column("cost_estimate", sa.Numeric(10, 4), server_default="0"),
        sa.Column("transfer_reason", sa.Text),
        sa.Column("metadata", postgresql.JSONB, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_calls_tenant_date", "calls", ["tenant_id", sa.text("started_at DESC")])
    op.create_index("idx_calls_caller_phone", "calls", ["caller_phone"])

    op.create_table(
        "call_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("call_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("calls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("content", sa.Text),
        sa.Column("function_name", sa.String(100)),
        sa.Column("function_args", postgresql.JSONB),
        sa.Column("function_result", postgresql.JSONB),
        sa.Column("audio_duration_ms", sa.Integer),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_call_messages_call", "call_messages", ["call_id", "created_at"])

    op.create_table(
        "appointments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id"), nullable=False),
        sa.Column("specialty_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("specialties.id")),
        sa.Column("call_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("calls.id")),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.SmallInteger, server_default="30"),
        sa.Column("status", sa.String(20), server_default="confirmed"),
        sa.Column("source", sa.String(20), server_default="ai_call"),
        sa.Column("notes", sa.Text),
        sa.Column("cancellation_reason", sa.Text),
        sa.Column("cancelled_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_appointments_doctor_date", "appointments", ["doctor_id", "scheduled_at"])
    op.create_index("idx_appointments_patient", "appointments", ["patient_id"])

    op.create_table(
        "faqs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("question", sa.Text, nullable=False),
        sa.Column("answer", sa.Text, nullable=False),
        sa.Column("is_active", sa.Boolean, server_default="true"),
        sa.Column("sort_order", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_faqs_tenant", "faqs", ["tenant_id"])

    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id")),
        sa.Column("appointment_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("appointments.id")),
        sa.Column("channel", sa.String(20), nullable=False),
        sa.Column("type", sa.String(30), nullable=False),
        sa.Column("status", sa.String(20), server_default="pending"),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("to_phone", sa.String(50), nullable=False),
        sa.Column("external_id", sa.String(100)),
        sa.Column("error_message", sa.Text),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_notifications_tenant_status", "notifications", ["tenant_id", "status"])


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("faqs")
    op.drop_table("appointments")
    op.drop_table("call_messages")
    op.drop_table("calls")
    op.drop_table("patients")
    op.drop_table("insurance_plans")
    op.drop_table("schedule_exceptions")
    op.drop_table("schedules")
    op.drop_table("doctor_specialties")
    op.drop_table("doctors")
    op.drop_table("specialties")
    op.drop_table("tenants")
