from pydantic import BaseModel, EmailStr


# ---------------- SIGNUP SCHEMA ----------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


# ---------------- LOGIN SCHEMA ----------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str