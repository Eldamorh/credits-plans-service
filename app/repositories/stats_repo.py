from decimal import Decimal

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import credits as mcr
from app.models import payments as mpay


class StatsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def totals_year(self, year: int):
        q1 = select(func.coalesce(func.sum(mcr.Credits.body), 0)).where(
            extract("year", mcr.Credits.issuance_date) == year
        )
        q2 = select(func.coalesce(func.sum(mpay.Payments.sum), 0)).where(
            extract("year", mpay.Payments.payment_date) == year
        )
        s1 = (await self.db.execute(q1)).scalar_one()
        s2 = (await self.db.execute(q2)).scalar_one()
        return s1, s2
