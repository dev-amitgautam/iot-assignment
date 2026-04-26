from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import auth, iot, users, ws
from app.core.config import settings
from app.core.database import mongo
from app.services.container import ws_manager
from app.services.user_service import UserService


@asynccontextmanager
async def lifespan(_: FastAPI):
    await mongo.connect()
    await ws_manager.start()
    await UserService.ensure_default_admin(
        settings.default_admin_username, settings.default_admin_password
    )
    yield
    await ws_manager.stop()
    await mongo.close()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(users.router, prefix=settings.api_prefix)
app.include_router(iot.router, prefix=settings.api_prefix)
app.include_router(ws.router, prefix=settings.api_prefix)
