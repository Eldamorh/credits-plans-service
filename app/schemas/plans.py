from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class PlanPerfItem(BaseModel):
    period: date
    category: str
    plan_sum: Decimal
    actual_sum: Decimal
    percent: float


class PlansPerfResponse(BaseModel):
    as_of: date
    items: list[PlanPerfItem]
