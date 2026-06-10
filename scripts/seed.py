"""Seed data para desarrollo local."""
import asyncio
import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.models.doctor import Doctor, DoctorSpecialty, Specialty
from app.models.faq import FAQ
from app.models.patient import InsurancePlan
from app.models.tenant import Tenant


async def seed():
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        existing = await session.execute(text("SELECT COUNT(*) FROM tenants"))
        if existing.scalar() > 0:
            print("Database already seeded. Skipping.")
            return

        tenant_id = uuid.uuid4()
        tenant = Tenant(
            id=tenant_id,
            name="Consultorio Demo",
            slug="consultorio-demo",
            twilio_phone=settings.TWILIO_PHONE_NUMBER or None,
            greeting_message=(
                "Hola, soy la recepcionista virtual del Consultorio Demo. "
                "¿Querés pedir un turno, cancelar un turno o hacer una consulta?"
            ),
            business_hours={
                "mon": {"open": "08:00", "close": "20:00"},
                "tue": {"open": "08:00", "close": "20:00"},
                "wed": {"open": "08:00", "close": "20:00"},
                "thu": {"open": "08:00", "close": "20:00"},
                "fri": {"open": "08:00", "close": "20:00"},
                "sat": {"open": "08:00", "close": "13:00"},
            },
            address="Av. Corrientes 1234, Piso 3, CABA",
            transfer_phone="+5491112345678",
        )
        session.add(tenant)

        clinica = Specialty(id=uuid.uuid4(), tenant_id=tenant_id, name="Clínica Médica")
        cardio = Specialty(id=uuid.uuid4(), tenant_id=tenant_id, name="Cardiología")
        derma = Specialty(id=uuid.uuid4(), tenant_id=tenant_id, name="Dermatología")
        traumato = Specialty(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            name="Traumatología",
            preparation_notes="Traer estudios previos si los tiene.",
        )
        session.add_all([clinica, cardio, derma, traumato])

        dr_lopez = Doctor(id=uuid.uuid4(), tenant_id=tenant_id, full_name="Dr. López", license_number="MN-12345")
        dr_garcia = Doctor(id=uuid.uuid4(), tenant_id=tenant_id, full_name="Dra. García", license_number="MN-23456")
        dr_martinez = Doctor(id=uuid.uuid4(), tenant_id=tenant_id, full_name="Dr. Martínez", license_number="MN-34567")
        session.add_all([dr_lopez, dr_garcia, dr_martinez])
        await session.flush()

        session.add_all([
            DoctorSpecialty(doctor_id=dr_lopez.id, specialty_id=clinica.id),
            DoctorSpecialty(doctor_id=dr_garcia.id, specialty_id=cardio.id),
            DoctorSpecialty(doctor_id=dr_garcia.id, specialty_id=clinica.id),
            DoctorSpecialty(doctor_id=dr_martinez.id, specialty_id=derma.id),
            DoctorSpecialty(doctor_id=dr_martinez.id, specialty_id=traumato.id),
        ])

        session.add_all([
            InsurancePlan(tenant_id=tenant_id, name="OSDE"),
            InsurancePlan(tenant_id=tenant_id, name="Swiss Medical"),
            InsurancePlan(tenant_id=tenant_id, name="Galeno"),
            InsurancePlan(tenant_id=tenant_id, name="Medifé"),
            InsurancePlan(tenant_id=tenant_id, name="Particular (sin obra social)"),
        ])

        faqs = [
            ("horarios", "¿Cuáles son los horarios de atención?",
             "Atendemos de lunes a viernes de 8 a 20hs y sábados de 8 a 13hs."),
            ("direccion", "¿Cuál es la dirección del consultorio?",
             "Estamos en Av. Corrientes 1234, Piso 3, CABA."),
            ("obras_sociales", "¿Qué obras sociales aceptan?",
             "Aceptamos OSDE, Swiss Medical, Galeno y Medifé. También atendemos particulares."),
            ("especialidades", "¿Qué especialidades tienen?",
             "Contamos con Clínica Médica, Cardiología, Dermatología y Traumatología."),
            ("medios_pago", "¿Qué medios de pago aceptan?",
             "Aceptamos efectivo, débito, crédito y transferencia bancaria."),
            ("preparacion", "¿Necesito preparación para los estudios?",
             "Depende del estudio. Para análisis de sangre se requiere ayuno de 8 horas. "
             "Para traumatología, traer estudios previos si los tiene."),
        ]
        for cat, q, a in faqs:
            session.add(FAQ(tenant_id=tenant_id, category=cat, question=q, answer=a))

        await session.commit()
        print(f"Seed completed. Tenant ID: {tenant_id}")
        print(f"  - Tenant: {tenant.name}")
        print(f"  - Doctors: Dr. López, Dra. García, Dr. Martínez")
        print(f"  - Specialties: Clínica, Cardio, Derma, Traumato")
        print(f"  - Insurance: OSDE, Swiss Medical, Galeno, Medifé")
        print(f"  - FAQs: {len(faqs)} loaded")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
