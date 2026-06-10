from fastapi import APIRouter, Request
from sqlalchemy import text

from app.database import async_session

router = APIRouter()


@router.get("/health")
async def health_check(request: Request):
    checks = {"api": "ok", "database": "unknown", "redis": "unknown"}

    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as e:
        checks["database"] = f"error: {e}"

    try:
        redis = request.app.state.redis
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as e:
        checks["redis"] = f"error: {e}"

    all_ok = all(v == "ok" for v in checks.values())
    return {"status": "healthy" if all_ok else "degraded", "checks": checks}
