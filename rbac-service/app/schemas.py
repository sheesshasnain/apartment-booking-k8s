from typing import Literal

from pydantic import BaseModel, EmailStr, Field


RoleName = Literal["user", "manager", "admin"]


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: RoleName


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenVerifyOut(BaseModel):
    user_id: int
    role: RoleName
    permissions: list[str]


class RoleUpdate(BaseModel):
    role: RoleName


class RoleOut(BaseModel):
    id: int
    name: RoleName
    permissions: list[str]
