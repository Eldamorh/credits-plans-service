from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CreditClosed(BaseModel):
    issuance_date: date
    closed: bool
    actual_return_date: date
    body: Decimal
    percent: Decimal
    payments_sum: Decimal


class CreditOpen(BaseModel):
    issuance_date: date
    closed: bool
    return_date: date
    days_overdue: int
    body: Decimal
    percent: Decimal
    payments_body_sum: Decimal
    payments_percent_sum: Decimal


class UserCreditsResponse(BaseModel):
    user_id: int
    credits: list[CreditClosed | CreditOpen]
