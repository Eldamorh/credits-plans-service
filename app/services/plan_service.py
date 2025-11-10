from datetime import date
from decimal import Decimal

from app.domain.constants import ISSUANCE_ALIASES
from app.repositories.plan_repo import PlanRepository
from app.schemas.plans import PlanPerfItem, PlansPerfResponse


class PlanService:
    def __init__(self, repo: PlanRepository):
        self.repo = repo

    async def insert_plans(self, rows: list[tuple[date, str, Decimal]]):
        to_insert: list[tuple[date, int, Decimal]] = []
        for period, category_name, amount in rows:
            cat_lower = category_name.strip().lower()
            cat_id = await self.repo.dict_id_by_aliases({cat_lower})
            if cat_id is None:
                raise ValueError(f"Unknown category in Dictionary: {category_name}")
            exists = await self.repo.plan_exists(period, cat_id)
            if exists:
                raise ValueError(
                    f"Plan already exists for period={period} category_id={cat_id}"
                )
            to_insert.append((period, cat_id, amount))
        await self.repo.insert_many(to_insert)

    async def plans_performance(self, as_of: date) -> PlansPerfResponse:
        start = date(as_of.year, as_of.month, 1)
        items: list[PlanPerfItem] = []
        rows = await self.repo.plans_for_month(as_of.year, as_of.month)
        cr_sum, pay_sum = await self.repo.month_sums(start, as_of)
        for plan, cat_name in rows:
            if (cat_name or "").strip().lower() in ISSUANCE_ALIASES:
                actual = cr_sum
            else:
                actual = pay_sum
            percent = (
                float(actual) / float(plan.sum) * 100.0
                if float(plan.sum) != 0.0
                else (100.0 if float(actual) == 0.0 else 0.0)
            )
            items.append(
                PlanPerfItem(
                    period=plan.period,
                    category=cat_name,
                    plan_sum=plan.sum,
                    actual_sum=actual,
                    percent=round(percent, 2),
                )
            )
        return PlansPerfResponse(as_of=as_of, items=items)
