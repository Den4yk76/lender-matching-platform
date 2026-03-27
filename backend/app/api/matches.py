from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.match import MatchResult, MatchResultDetail, MatchRun
from app.schemas.match import MatchRunResponse, MatchResultResponse

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("/runs/{run_id}", response_model=MatchRunResponse)
async def get_match_run(run_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(MatchRun)
        .options(selectinload(MatchRun.results).selectinload(MatchResult.details))
        .where(MatchRun.id == run_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Match run not found")
    return run


@router.get("/results/{result_id}", response_model=MatchResultResponse)
async def get_match_result(result_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(MatchResult)
        .options(selectinload(MatchResult.details))
        .where(MatchResult.id == result_id)
    )
    match_result = result.scalar_one_or_none()
    if not match_result:
        raise HTTPException(status_code=404, detail="Match result not found")
    return match_result
