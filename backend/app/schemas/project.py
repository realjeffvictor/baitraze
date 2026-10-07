from typing import Literal

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    currency: Literal["USD", "NGN", "GBP", "EUR", "JPY", "CNY"] = "USD"


class ProjectOut(BaseModel):
    id: int
    name: str
    currency: str
    owner_id: int

    class Config:
        from_attributes = True