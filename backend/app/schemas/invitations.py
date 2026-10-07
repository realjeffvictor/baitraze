# backend/app/schemas/invitation.py

from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class InvitationCreate(BaseModel):
    email: EmailStr
    project_id: int
    role: Literal["viewer", "supplier"]
    item_name: str | None = Field(default=None, min_length=1, max_length=120)


class InvitationAccept(BaseModel):
    invitation_id: int
    code: str = Field(min_length=6, max_length=12)


class InvitationDecline(BaseModel):
    invitation_id: int


class SupplierReviewCreate(BaseModel):
    project_id: int
    item_name: str = Field(min_length=1, max_length=120)
    status: Literal["accepted", "disputed"]
    note: str | None = Field(default=None, max_length=1000)