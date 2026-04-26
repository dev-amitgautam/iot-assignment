from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_username
from app.models.schemas import IoTDataIn, IoTDataOut
from app.services.container import iot_service

router = APIRouter(tags=["iot"], dependencies=[Depends(get_current_username)])


@router.post("/iot/data", response_model=IoTDataOut, status_code=201)
async def ingest_iot_data(payload: IoTDataIn) -> IoTDataOut:
    return await iot_service.ingest(payload)


@router.get("/users/{user_id}/iot/latest", response_model=IoTDataOut)
async def latest_iot_data(user_id: str) -> IoTDataOut:
    return await iot_service.latest(user_id)


@router.get("/users/{user_id}/iot/history", response_model=list[IoTDataOut])
async def history_iot_data(
    user_id: str, limit: int = Query(default=50, ge=1, le=1000)
) -> list[IoTDataOut]:
    return await iot_service.history(user_id, limit)
