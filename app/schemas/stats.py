from decimal import Decimal

from pydantic import BaseModel


class YearMonthRow(BaseModel):
    year: int
    month: int
    issuances_count: int
    issuances_plan_sum: Decimal
    issuances_sum: Decimal
    issuances_plan_percent: float
    payments_count: int
    payments_plan_sum: Decimal
    payments_sum: Decimal
    payments_plan_percent: float
    share_issuances_of_year: float
    share_payments_of_year: float


class YearPerfResponse(BaseModel):
    year: int
    rows: list[YearMonthRow]
