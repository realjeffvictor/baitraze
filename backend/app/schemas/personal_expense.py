from datetime import datetime
from decimal import Decimal

from typing import Literal

from pydantic import BaseModel, Field


class PersonalExpenseCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: Literal["USD", "NGN", "GBP", "EUR", "JPY", "CNY"] = "USD"
    category: str = Field(min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=240)
    spent_at: datetime | None = None


class PersonalExpenseOut(BaseModel):
    id: int
    amount: Decimal
    currency: str
    category: str
    description: str | None
    spent_at: datetime
