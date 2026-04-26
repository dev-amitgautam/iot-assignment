import asyncio
import contextlib
import json
from collections import defaultdict

from fastapi import WebSocket
from redis.asyncio import Redis

from app.core.config import settings


class WebSocketManager:
    def __init__(self) -> None:
        self.connections: dict[str, set[WebSocket]] = defaultdict(set)
        self.redis: Redis | None = None
        self.redis_task: asyncio.Task | None = None

    async def start(self) -> None:
        if settings.use_redis_pubsub:
            self.redis = Redis.from_url(settings.redis_url, decode_responses=True)
            self.redis_task = asyncio.create_task(self._consume_pubsub())

    async def stop(self) -> None:
        if self.redis_task:
            self.redis_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self.redis_task
        if self.redis:
            await self.redis.close()

    async def subscribe(self, user_id: str, websocket: WebSocket) -> None:
        self.connections[user_id].add(websocket)

    async def unsubscribe(self, user_id: str, websocket: WebSocket) -> None:
        self.connections[user_id].discard(websocket)
        if not self.connections[user_id]:
            self.connections.pop(user_id, None)

    async def broadcast(self, user_id: str, payload: dict) -> None:
        await self._broadcast_local(user_id, payload)
        if settings.use_redis_pubsub and self.redis:
            await self.redis.publish(f"iot_stream:{user_id}", json.dumps(payload))

    async def _broadcast_local(self, user_id: str, payload: dict) -> None:
        active_connections = self.connections.get(user_id)
        if not active_connections:
            return
        dead_connections: list[WebSocket] = []
        for ws in active_connections:
            try:
                await ws.send_json(payload)
            except Exception:
                dead_connections.append(ws)
        for ws in dead_connections:
            active_connections.discard(ws)
        if not active_connections:
            self.connections.pop(user_id, None)

    async def _consume_pubsub(self) -> None:
        assert self.redis is not None
        pubsub = self.redis.pubsub()
        await pubsub.psubscribe("iot_stream:*")
        try:
            async for message in pubsub.listen():
                if message.get("type") != "pmessage":
                    continue
                channel = message["channel"]
                user_id = channel.split("iot_stream:")[-1]
                payload = json.loads(message["data"])
                await self._broadcast_local(user_id, payload)
        finally:
            await pubsub.close()
