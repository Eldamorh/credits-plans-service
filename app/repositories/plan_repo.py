from datetime import date
from decimal import Decimal

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import credits as mcr
from app.models import dictionary as md
from app.models import payments as mpay
from app.models import plans as mpl


class PlanRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def dict_id_by_aliases(self, aliases: set[str]) -> int | None:
        q = select(md.Dictionary.id, md.Dictionary.name)
        rows = (await self.db.execute(q)).all()
        for _id, name in rows:
            if (name or "").strip().lower() in aliases:
                return _id
        return None

    async def plan_exists(self, period: date, category_id: int) -> bool:
        q = (
            select(func.count())
            .select_from(mpl.Plans)
            .where(
                (mpl.Plans.period == period) & (mpl.Plans.category_id == category_id)
            )
        )
        return (await self.db.execute(q)).scalar_one() > 0

    async def insert_many(self, plans: list[tuple[date, int, Decimal]]):
        objs = [mpl.Plans(period=p, category_id=cid, sum=s) for (p, cid, s) in plans]
        self.db.add_all(objs)
        await self.db.flush()

    async def plans_for_month(self, year: int, month: int):
        q = (
            select(mpl.Plans, md.Dictionary.name)
            .join(md.Dictionary, md.Dictionary.id == mpl.Plans.category_id)
            .where(
                extract("year", mpl.Plans.period) == year,
                extract("month", mpl.Plans.period) == month,
            )
        )
        res = await self.db.execute(q)
        return res.all()

    async def month_sums(self, start: date, end: date):
        q_cr_sum = select(func.coalesce(func.sum(mcr.Credits.body), 0)).where(
            (mcr.Credits.issuance_date >= start) & (mcr.Credits.issuance_date <= end)
        )
        q_pay_sum = select(func.coalesce(func.sum(mpay.Payments.sum), 0)).where(
            (mpay.Payments.payment_date >= start) & (mpay.Payments.payment_date <= end)
        )
        cr_sum = (await self.db.execute(q_cr_sum)).scalar_one()
        pay_sum = (await self.db.execute(q_pay_sum)).scalar_one()
        return cr_sum, pay_sum

    async def year_rollups(self, year: int):
        q_cr = (
            select(
                extract("month", mcr.Credits.issuance_date).label("m"),
                func.count().label("cnt"),
                func.coalesce(func.sum(mcr.Credits.body), 0).label("sum"),
            )
            .where(extract("year", mcr.Credits.issuance_date) == year)
            .group_by("m")
        )
        q_pay = (
            select(
                extract("month", mpay.Payments.payment_date).label("m"),
                func.count().label("cnt"),
                func.coalesce(func.sum(mpay.Payments.sum), 0).label("sum"),
            )
            .where(extract("year", mpay.Payments.payment_date) == year)
            .group_by("m")
        )
        q_plan = (
            select(
                extract("month", mpl.Plans.period).label("m"),
                md.Dictionary.name,
                func.coalesce(func.sum(mpl.Plans.sum), 0).label("sum"),
            )
            .join(md.Dictionary, md.Dictionary.id == mpl.Plans.category_id)
            .where(extract("year", mpl.Plans.period) == year)
            .group_by("m", md.Dictionary.name)
        )
        cr_rows = (await self.db.execute(q_cr)).all()
        pay_rows = (await self.db.execute(q_pay)).all()
        plan_rows = (await self.db.execute(q_plan)).all()
        return cr_rows, pay_rows, plan_rows
