from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings


class MongoManager:
    def __init__(self) -> None:
        self.client: AsyncIOMotorClient | None = None
        self.db: AsyncIOMotorDatabase | None = None

    async def connect(self) -> None:
        self.client = AsyncIOMotorClient(settings.mongo_uri)
        self.db = self.client[settings.mongo_db_name]
        await self.db.users.create_index("user_id", unique=True)
        await self.db.users.create_index("username", unique=True, sparse=True)
        await self.db.iot_data.create_index([("user_id", 1), ("timestamp", -1)])

    async def close(self) -> None:
        if self.client:
            self.client.close()


mongo = MongoManager()


def get_database() -> AsyncIOMotorDatabase:
    if mongo.db is None:
        raise RuntimeError("Database is not initialized")
    return mongo.db
