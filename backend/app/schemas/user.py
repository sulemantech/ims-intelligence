from app.schemas.base import ORMModel


class UserOut(ORMModel):
    id: int
    email: str
    role: str
    employee_id: int | None
    is_active: bool


class LoginRequest(ORMModel):
    email: str
    password: str


class TokenResponse(ORMModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
