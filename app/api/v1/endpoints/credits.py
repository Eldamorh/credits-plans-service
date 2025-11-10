from fastapi import APIRouter
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import AuthDep, DBDep
from app.repositories.credit_repo import CreditRepository
from app.schemas.credits import UserCreditsResponse
from app.services.credit_service import CreditService

router = APIRouter()


@router.get(
    "/user_credits/{user_id}",
    response_model=UserCreditsResponse,
    dependencies=[AuthDep],
)
async def user_credits(user_id: int, db: AsyncSession = DBDep):
    service = CreditService(CreditRepository(db))
    return await service.user_credits(user_id)
