import asyncio
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, status
from pydantic import ValidationError

from app.api.deps import extract_ws_token, validate_ws_token
from app.models.schemas import IoTDataIn
from app.services.container import iot_service, ws_manager

router = APIRouter(tags=["ws"])


async def _close_when_token_expires(websocket: WebSocket, exp: int) -> None:
    wait_for = max(0, exp - int(datetime.now(UTC).timestamp()))
    await asyncio.sleep(wait_for)
    await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Token expired")


@router.websocket("/ws/ingest")
async def ws_ingest(websocket: WebSocket) -> None:
    token = extract_ws_token(websocket)
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Missing token")
        return
    try:
        _, exp = validate_ws_token(token)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid token")
        return

    await websocket.accept()
    expiry_task = asyncio.create_task(_close_when_token_expires(websocket, exp))
    try:
        while True:
            body = await websocket.receive_json()
            try:
                payload = IoTDataIn(**body)
                stored = await iot_service.ingest(payload)
                await websocket.send_json({"event": "INGESTED", "data": stored.model_dump()})
            except ValidationError as exc:
                await websocket.send_json({"event": "ERROR", "message": str(exc)})
            except HTTPException as exc:
                await websocket.send_json({"event": "ERROR", "message": exc.detail})
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        expiry_task.cancel()


@router.websocket("/ws/subscribe")
async def ws_subscribe(websocket: WebSocket) -> None:
    token = extract_ws_token(websocket)
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Missing token")
        return
    user_id = websocket.query_params.get("user_id")
    if not user_id:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Missing user_id")
        return
    try:
        _, exp = validate_ws_token(token)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid token")
        return

    await websocket.accept()
    await ws_manager.subscribe(user_id, websocket)
    expiry_task = asyncio.create_task(_close_when_token_expires(websocket, exp))
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        expiry_task.cancel()
        await ws_manager.unsubscribe(user_id, websocket)
