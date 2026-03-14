from fastapi import APIRouter
from ..models import AccessLog
from icecream import ic

router = APIRouter()

@router.get("/logs", tags=["Logs"])
async def get_logs():
    logs = await AccessLog.all()
    logs.reverse()
    return logs