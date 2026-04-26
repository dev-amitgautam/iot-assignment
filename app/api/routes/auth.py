from fastapi import APIRouter, HTTPException, status

from app.core.security import create_access_token
from app.models.schemas import LoginRequest, SignupRequest, TokenResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=201)
async def signup(payload: SignupRequest) -> dict[str, str]:
    await UserService.signup(payload)
    return {"message": "User created"}


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest) -> TokenResponse:
    valid = await UserService.authenticate(payload.username, payload.password)
    if not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password"
        )
    return TokenResponse(access_token=create_access_token(payload.username))
