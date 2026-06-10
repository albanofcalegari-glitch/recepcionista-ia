import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Form, Request
from fastapi.responses import Response
from sqlalchemy import select

from app.database import async_session
from app.models.call import Call
from app.models.tenant import Tenant

router = APIRouter()
logger = logging.getLogger(__name__)

TWIML_GREETING = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="es-MX" voice="Polly.Mia">
        {greeting}
    </Say>
    <Gather input="speech" language="es-AR" timeout="5" action="/api/v1/voice/handle-input">
        <Say language="es-MX" voice="Polly.Mia">
            Por favor, decime qué necesitás.
        </Say>
    </Gather>
    <Say language="es-MX" voice="Polly.Mia">
        No recibí tu respuesta. Si necesitás algo, por favor llamá nuevamente. Hasta luego.
    </Say>
</Response>"""

TWIML_SIMPLE_GREETING = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="es-MX" voice="Polly.Mia">
        Hola, soy la recepcionista virtual del consultorio.
        ¿Querés pedir un turno, cancelar un turno o hacer una consulta?
    </Say>
    <Pause length="10"/>
    <Say language="es-MX" voice="Polly.Mia">
        Gracias por llamar. Hasta luego.
    </Say>
</Response>"""


@router.post("/incoming")
async def voice_incoming(
    request: Request,
    CallSid: str = Form(default=""),
    From: str = Form(default=""),
    To: str = Form(default=""),
    CallStatus: str = Form(default=""),
):
    logger.info(f"Incoming call: SID={CallSid} From={From} To={To} Status={CallStatus}")

    tenant = None
    greeting = None

    try:
        async with async_session() as session:
            result = await session.execute(
                select(Tenant).where(Tenant.twilio_phone == To, Tenant.is_active.is_(True))
            )
            tenant = result.scalar_one_or_none()

            if tenant:
                greeting = tenant.greeting_message

            call = Call(
                tenant_id=tenant.id if tenant else None,
                twilio_call_sid=CallSid,
                caller_phone=From,
                direction="inbound",
                status="in_progress",
            )
            session.add(call)
            await session.commit()
            logger.info(f"Call recorded: {call.id}")
    except Exception as e:
        logger.error(f"Error recording call: {e}")

    if greeting:
        twiml = TWIML_GREETING.format(greeting=greeting)
    else:
        twiml = TWIML_SIMPLE_GREETING

    return Response(content=twiml, media_type="application/xml")


@router.post("/handle-input")
async def handle_input(
    request: Request,
    SpeechResult: str = Form(default=""),
    CallSid: str = Form(default=""),
    Confidence: str = Form(default=""),
):
    logger.info(f"Speech input: SID={CallSid} Text='{SpeechResult}' Confidence={Confidence}")

    speech = SpeechResult.lower().strip()

    if any(word in speech for word in ["turno", "cita", "reservar", "sacar"]):
        response_text = (
            "Entendido, querés pedir un turno. "
            "Por el momento estamos configurando esta función. "
            "Por favor, llamá a la recepción para coordinar tu turno. Gracias."
        )
    elif any(word in speech for word in ["cancelar", "anular"]):
        response_text = (
            "Entendido, querés cancelar un turno. "
            "Por el momento estamos configurando esta función. "
            "Por favor, llamá a la recepción para gestionar la cancelación. Gracias."
        )
    elif any(word in speech for word in ["horario", "hora", "abierto", "atienden"]):
        response_text = (
            "Nuestro horario de atención es de lunes a viernes de 8 a 20 horas "
            "y sábados de 8 a 13 horas. ¿Necesitás algo más?"
        )
    elif any(word in speech for word in ["dirección", "ubicación", "dónde", "donde"]):
        response_text = (
            "Por el momento no tengo cargada la dirección del consultorio. "
            "Por favor, llamá a la recepción para consultar. Gracias."
        )
    elif any(word in speech for word in ["persona", "humano", "recepción", "operador"]):
        response_text = (
            "Te voy a transferir con la recepción. Un momento por favor."
        )
    else:
        response_text = (
            f"Escuché: {SpeechResult}. "
            "Disculpá, por el momento solo puedo ayudarte con turnos, "
            "cancelaciones y consultas de horarios. "
            "¿Querés que te transfiera con la recepción?"
        )

    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="es-MX" voice="Polly.Mia">{response_text}</Say>
    <Pause length="2"/>
    <Say language="es-MX" voice="Polly.Mia">Gracias por llamar. Hasta luego.</Say>
</Response>"""

    return Response(content=twiml, media_type="application/xml")


@router.post("/status")
async def voice_status(
    request: Request,
    CallSid: str = Form(default=""),
    CallStatus: str = Form(default=""),
    CallDuration: str = Form(default="0"),
):
    logger.info(f"Call status: SID={CallSid} Status={CallStatus} Duration={CallDuration}s")

    try:
        async with async_session() as session:
            result = await session.execute(
                select(Call).where(Call.twilio_call_sid == CallSid)
            )
            call = result.scalar_one_or_none()
            if call:
                call.status = CallStatus
                call.ended_at = datetime.now(timezone.utc)
                call.duration_seconds = int(CallDuration) if CallDuration else 0
                if CallStatus == "completed":
                    call.resolution = "resolved"
                elif CallStatus in ("busy", "no-answer", "failed"):
                    call.resolution = "abandoned"
                await session.commit()
                logger.info(f"Call {call.id} updated: {CallStatus}")
    except Exception as e:
        logger.error(f"Error updating call status: {e}")

    return Response(content="<Response/>", media_type="application/xml")
