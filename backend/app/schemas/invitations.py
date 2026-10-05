# backend/app/schemas/invitation.py

from pydantic import BaseModel
from typing import Optional

class InvitationCreate(BaseModel):
    email: str
    project_id: int
    role: str

class InvitationResponse(BaseModel):
    id: int
    email: str
    project_id: int
    role: str
    status: str