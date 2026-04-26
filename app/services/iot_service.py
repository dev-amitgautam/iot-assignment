from fastapi import HTTPException

from app.core.database import get_database
from app.models.schemas import IoTDataIn, IoTDataOut
from app.services.user_service import UserService
from app.services.ws_manager import WebSocketManager


class IoTService:
    def __init__(self, ws_manager: WebSocketManager) -> None:
        self.ws_manager = ws_manager

    async def ingest(self, payload: IoTDataIn) -> IoTDataOut:
        db = get_database()
        await UserService.get_active_user(payload.user_id)
        doc = payload.model_dump()
        await db.iot_data.insert_one(doc)
        out = IoTDataOut(**doc)
        await self.ws_manager.broadcast(
            payload.user_id, {"event": "NEW_DATA", "data": out.model_dump()}
        )
        return out

    @staticmethod
    async def latest(user_id: str) -> IoTDataOut:
        db = get_database()
        await UserService.get_user(user_id)
        row = await db.iot_data.find_one({"user_id": user_id}, sort=[("timestamp", -1)])
        if not row:
            raise HTTPException(status_code=404, detail="No IoT data found for user")
        return IoTDataOut(**{k: row[k] for k in IoTDataOut.model_fields})

    @staticmethod
    async def history(user_id: str, limit: int) -> list[IoTDataOut]:
        db = get_database()
        await UserService.get_user(user_id)
        cursor = db.iot_data.find({"user_id": user_id}).sort("timestamp", -1).limit(limit)
        items = await cursor.to_list(length=limit)
        return [IoTDataOut(**{k: row[k] for k in IoTDataOut.model_fields}) for row in items]
