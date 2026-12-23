
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class Transaction(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    transaction_id: str = Field(min_length=1)
    customer_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    transaction_type: Literal["Transfer", "Withdrawal", "Payment"]
    location: str = Field(min_length=1)
    timestamp: datetime
    status: Literal["Successful", "Pending", "Failed"]



class TransactionUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    customer_id: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)
    transaction_type: Literal["Transfer", "Withdrawal", "Payment"] | None = None
    location: str | None = Field(default=None, min_length=1)
    timestamp: datetime | None = None
    status: Literal["Successful", "Pending", "Failed"] | None = None