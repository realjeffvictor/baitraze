from pydantic import BaseModel, EmailStr


# ---------------- SIGNUP ----------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


# ---------------- LOGIN ----------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# ---------------- RESPONSE ----------------
class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True