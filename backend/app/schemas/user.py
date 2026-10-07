from pydantic import BaseModel, EmailStr, Field


# ---------------- SIGNUP SCHEMA ----------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


# ---------------- LOGIN SCHEMA ----------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetComplete(BaseModel):
    token: str = Field(min_length=32, max_length=128)
    new_password: str = Field(min_length=8, max_length=72)