from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.constants import BODY_ALIASES, PERCENT_ALIASES
from app.models import credits as mcr
from app.models import dictionary as md
from app.models import payments as mpay


class CreditRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_credits(self, user_id: int):
        stmt = select(mcr.Credits).where(mcr.Credits.user_id == user_id)
        res = await self.db.execute(stmt)
        return res.scalars().all()

    async def dict_ids(self):
        q = select(md.Dictionary.id, md.Dictionary.name)
        rows = (await self.db.execute(q)).all()
        body_id = None
        percent_id = None
        for _id, name in rows:
            nm = (name or "").strip().lower()
            if nm in BODY_ALIASES:
                body_id = _id
            if nm in PERCENT_ALIASES:
                percent_id = _id
        return body_id, percent_id

    async def payments_sum(self, credit_id: int) -> Decimal:
        q = select(func.coalesce(func.sum(mpay.Payments.sum), 0)).where(
            mpay.Payments.credit_id == credit_id
        )
        return (await self.db.execute(q)).scalar_one()

    async def payments_split(
        self, credit_id: int, body_id: int | None, percent_id: int | None
    ):
        sum_body = Decimal("0")
        sum_percent = Decimal("0")
        if body_id is not None:
            q1 = select(func.coalesce(func.sum(mpay.Payments.sum), 0)).where(
                (mpay.Payments.credit_id == credit_id)
                & (mpay.Payments.type_id == body_id)
            )
            sum_body = (await self.db.execute(q1)).scalar_one()
        if percent_id is not None:
            q2 = select(func.coalesce(func.sum(mpay.Payments.sum), 0)).where(
                (mpay.Payments.credit_id == credit_id)
                & (mpay.Payments.type_id == percent_id)
            )
            sum_percent = (await self.db.execute(q2)).scalar_one()
        return sum_body, sum_percent
