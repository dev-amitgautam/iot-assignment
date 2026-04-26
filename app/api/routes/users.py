from fastapi import APIRouter, Depends

from app.api.deps import get_current_username
from app.models.schemas import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(get_current_username)])


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(payload: UserCreate) -> UserResponse:
    return await UserService.create_user(payload)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, payload: UserUpdate) -> UserResponse:
    return await UserService.update_user(user_id, payload)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str) -> UserResponse:
    return await UserService.get_user(user_id)
