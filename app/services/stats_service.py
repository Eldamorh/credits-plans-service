from collections import defaultdict
from decimal import Decimal

from app.domain.constants import ISSUANCE_ALIASES
from app.repositories.plan_repo import PlanRepository
from app.repositories.stats_repo import StatsRepository
from app.schemas.stats import YearMonthRow, YearPerfResponse


class StatsService:
    def __init__(self, plan_repo: PlanRepository, stats_repo: StatsRepository):
        self.plan_repo = plan_repo
        self.stats_repo = stats_repo

    async def year_performance(self, year: int) -> YearPerfResponse:
        cr_rows, pay_rows, plan_rows = await self.plan_repo.year_rollups(year)
        total_cr, total_pay = await self.stats_repo.totals_year(year)

        cr_count = defaultdict(int)
        cr_sum = defaultdict(Decimal)
        for m, cnt, s in cr_rows:
            m = int(m)
            cr_count[m] = int(cnt)
            cr_sum[m] = s

        pay_count = defaultdict(int)
        pay_sum = defaultdict(Decimal)
        for m, cnt, s in pay_rows:
            m = int(m)
            pay_count[m] = int(cnt)
            pay_sum[m] = s

        plan_issue = defaultdict(Decimal)
        plan_collect = defaultdict(Decimal)
        for m, cat_name, s in plan_rows:
            m = int(m)
            if (cat_name or "").strip().lower() in ISSUANCE_ALIASES:
                plan_issue[m] = s
            else:
                plan_collect[m] = s

        rows: list[YearMonthRow] = []
        for month in range(1, 13):
            is_plan = plan_issue.get(month, Decimal("0"))
            ic_sum = cr_sum.get(month, Decimal("0"))
            ipct = (
                float(ic_sum) / float(is_plan) * 100.0
                if float(is_plan) != 0.0
                else (100.0 if float(ic_sum) == 0.0 else 0.0)
            )

            ps_plan = plan_collect.get(month, Decimal("0"))
            ps_sum = pay_sum.get(month, Decimal("0"))
            ppct = (
                float(ps_sum) / float(ps_plan) * 100.0
                if float(ps_plan) != 0.0
                else (100.0 if float(ps_sum) == 0.0 else 0.0)
            )

            share_i = (
                (float(ic_sum) / float(total_cr) * 100.0)
                if float(total_cr) != 0.0
                else 0.0
            )
            share_p = (
                (float(ps_sum) / float(total_pay) * 100.0)
                if float(total_pay) != 0.0
                else 0.0
            )

            rows.append(
                YearMonthRow(
                    year=year,
                    month=month,
                    issuances_count=cr_count.get(month, 0),
                    issuances_plan_sum=is_plan,
                    issuances_sum=ic_sum,
                    issuances_plan_percent=round(ipct, 2),
                    payments_count=pay_count.get(month, 0),
                    payments_plan_sum=ps_plan,
                    payments_sum=ps_sum,
                    payments_plan_percent=round(ppct, 2),
                    share_issuances_of_year=round(share_i, 2),
                    share_payments_of_year=round(share_p, 2),
                )
            )
        return YearPerfResponse(year=year, rows=rows)
