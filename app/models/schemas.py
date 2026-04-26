from datetime import UTC, datetime

from pydantic import BaseModel, Field, field_validator


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class SignupRequest(BaseModel):
    username: str
    password: str = Field(min_length=6)


class UserCreate(BaseModel):
    user_id: str
    name: str
    status: str = Field(pattern="^(active|inactive)$")


class UserUpdate(BaseModel):
    name: str | None = None
    status: str | None = Field(default=None, pattern="^(active|inactive)$")


class UserResponse(BaseModel):
    user_id: str
    name: str
    status: str


class IoTDataIn(BaseModel):
    user_id: str
    metric_1: float
    metric_2: float
    metric_3: float
    timestamp: int

    @field_validator("metric_1")
    @classmethod
    def validate_metric_1(cls, value: float) -> float:
        if not 0 <= value <= 100:
            raise ValueError("metric_1 must be between 0 and 100")
        return value

    @field_validator("metric_2")
    @classmethod
    def validate_metric_2(cls, value: float) -> float:
        if not 0 <= value <= 200:
            raise ValueError("metric_2 must be between 0 and 200")
        return value

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: int) -> int:
        now = int(datetime.now(UTC).timestamp())
        if value > now:
            raise ValueError("timestamp must not be in the future")
        return value


class IoTDataOut(BaseModel):
    user_id: str
    metric_1: float
    metric_2: float
    metric_3: float
    timestamp: int
