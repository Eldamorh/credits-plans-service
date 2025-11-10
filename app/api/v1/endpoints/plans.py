from datetime import date

from fastapi import APIRouter, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import AuthDep, DBDep
from app.repositories.plan_repo import PlanRepository
from app.repositories.stats_repo import StatsRepository
from app.schemas.plans import PlansPerfResponse
from app.schemas.stats import YearPerfResponse
from app.services.plan_service import PlanService
from app.services.stats_service import StatsService
from app.utils.excel import parse_plans_excel

router = APIRouter()


@router.post("/plans_insert", dependencies=[AuthDep])
async def plans_insert(file: UploadFile = File(...), db: AsyncSession = DBDep):
    if not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=400, detail="Please upload an Excel file (.xlsx/.xls)"
        )
    data = await file.read()
    try:
        rows = parse_plans_excel(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    service = PlanService(PlanRepository(db))
    try:
        await service.insert_plans([(r.period, r.category, r.sum) for r in rows])
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"status": "ok", "inserted": len(rows)}


@router.get(
    "/plans_performance", response_model=PlansPerfResponse, dependencies=[AuthDep]
)
async def plans_performance(as_of: date, db: AsyncSession = DBDep):
    service = PlanService(PlanRepository(db))
    return await service.plans_performance(as_of)


@router.get(
    "/year_performance", response_model=YearPerfResponse, dependencies=[AuthDep]
)
async def year_performance(year: int, db: AsyncSession = DBDep):
    service = StatsService(PlanRepository(db), StatsRepository(db))
    return await service.year_performance(year)
