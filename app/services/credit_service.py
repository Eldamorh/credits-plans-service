from datetime import date

from app.repositories.credit_repo import CreditRepository
from app.schemas.credits import CreditClosed, CreditOpen, UserCreditsResponse


class CreditService:
    def __init__(self, repo: CreditRepository):
        self.repo = repo

    async def user_credits(self, user_id: int) -> UserCreditsResponse:
        credits = await self.repo.get_user_credits(user_id)
        body_id, percent_id = await self.repo.dict_ids()
        items = []
        today = date.today()
        for c in credits:
            if c.actual_return_date is not None:
                payments_sum = await self.repo.payments_sum(c.id)
                items.append(
                    CreditClosed(
                        issuance_date=c.issuance_date,
                        closed=True,
                        actual_return_date=c.actual_return_date,
                        body=c.body,
                        percent=c.percent,
                        payments_sum=payments_sum,
                    )
                )
            else:
                d_overdue = max(0, (today - c.return_date).days)
                sum_body, sum_percent = await self.repo.payments_split(
                    c.id, body_id, percent_id
                )
                items.append(
                    CreditOpen(
                        issuance_date=c.issuance_date,
                        closed=False,
                        return_date=c.return_date,
                        days_overdue=d_overdue,
                        body=c.body,
                        percent=c.percent,
                        payments_body_sum=sum_body,
                        payments_percent_sum=sum_percent,
                    )
                )
        return UserCreditsResponse(user_id=user_id, credits=items)
