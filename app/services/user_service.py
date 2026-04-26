from fastapi import HTTPException, status
from pymongo import ReturnDocument

from app.core.database import get_database
from app.core.security import get_password_hash, verify_password
from app.models.schemas import SignupRequest, UserCreate, UserResponse, UserUpdate


class UserService:
    @staticmethod
    async def ensure_default_admin(username: str, password: str) -> None:
        db = get_database()
        existing = await db.users.find_one({"username": username})
        if existing:
            return
        await db.users.insert_one(
            {
                "user_id": "AUTH_ADMIN",
                "username": username,
                "password_hash": get_password_hash(password),
                "name": "System Admin",
                "status": "active",
                "is_auth_user": True,
            }
        )

    @staticmethod
    async def signup(payload: SignupRequest) -> None:
        db = get_database()
        existing = await db.users.find_one({"username": payload.username})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Username already exists"
            )
        await db.users.insert_one(
            {
                "user_id": f"AUTH_{payload.username}",
                "username": payload.username,
                "password_hash": get_password_hash(payload.password),
                "name": payload.username,
                "status": "active",
                "is_auth_user": True,
            }
        )

    @staticmethod
    async def authenticate(username: str, password: str) -> bool:
        db = get_database()
        user = await db.users.find_one({"username": username, "is_auth_user": True})
        if not user:
            return False
        return verify_password(password, user["password_hash"])

    @staticmethod
    async def create_user(payload: UserCreate) -> UserResponse:
        db = get_database()
        existing = await db.users.find_one(
            {"user_id": payload.user_id, "is_auth_user": {"$ne": True}}
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="User already exists"
            )
        await db.users.insert_one(
            {
                "user_id": payload.user_id,
                "name": payload.name,
                "status": payload.status,
                "is_auth_user": False,
            }
        )
        return UserResponse(**payload.model_dump())

    @staticmethod
    async def update_user(user_id: str, payload: UserUpdate) -> UserResponse:
        db = get_database()
        update_doc = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not update_doc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update"
            )
        result = await db.users.find_one_and_update(
            {"user_id": user_id, "is_auth_user": {"$ne": True}},
            {"$set": update_doc},
            return_document=ReturnDocument.AFTER,
        )
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse(user_id=result["user_id"], name=result["name"], status=result["status"])

    @staticmethod
    async def get_user(user_id: str) -> UserResponse:
        db = get_database()
        user = await db.users.find_one(
            {"user_id": user_id, "is_auth_user": {"$ne": True}}
        )
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse(user_id=user["user_id"], name=user["name"], status=user["status"])

    @staticmethod
    async def get_active_user(user_id: str) -> dict:
        db = get_database()
        user = await db.users.find_one(
            {"user_id": user_id, "is_auth_user": {"$ne": True}}
        )
        if not user:
            raise HTTPException(status_code=404, detail="User does not exist")
        if user["status"] != "active":
            raise HTTPException(status_code=400, detail="User is not active")
        return user
