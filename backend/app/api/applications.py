from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.application import Application
from app.models.match import MatchRun
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationUpdate
from app.schemas.match import MatchRunResponse, MatchTriggerResponse

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationResponse])
async def list_applications(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Application).order_by(Application.created_at.desc())
    if status:
        query = query.where(Application.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{app_id}", response_model=ApplicationResponse)
async def get_application(app_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Application).where(Application.id == app_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("", response_model=ApplicationResponse, status_code=201)
async def create_application(data: ApplicationCreate, db: AsyncSession = Depends(get_db)):
    app = Application(**data.model_dump())
    # Derive equipment age if year provided
    if app.equipment_year and not app.equipment_age_years:
        from datetime import datetime
        app.equipment_age_years = datetime.now().year - app.equipment_year
    db.add(app)
    await db.commit()
    await db.refresh(app)
    return app


@router.put("/{app_id}", response_model=ApplicationResponse)
async def update_application(app_id: str, data: ApplicationUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Application).where(Application.id == app_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(app, key, value)
    # Re-derive equipment age
    if app.equipment_year and not app.equipment_age_years:
        from datetime import datetime
        app.equipment_age_years = datetime.now().year - app.equipment_year
    await db.commit()
    await db.refresh(app)
    return app


@router.delete("/{app_id}", status_code=204)
async def delete_application(app_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Application).where(Application.id == app_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    await db.delete(app)
    await db.commit()


@router.post("/{app_id}/match", response_model=MatchTriggerResponse)
async def trigger_matching(
    app_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Application).where(Application.id == app_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    # Create match run
    match_run = MatchRun(application_id=app_id, status="pending")
    db.add(match_run)
    app.status = "processing"
    await db.commit()
    await db.refresh(match_run)

    # Run matching in background
    from app.services.matching_service import run_matching
    background_tasks.add_task(run_matching, match_run.id, app_id)

    return MatchTriggerResponse(
        match_run_id=match_run.id,
        status="pending",
        message="Matching initiated",
    )


@router.get("/{app_id}/matches", response_model=list[MatchRunResponse])
async def get_application_matches(app_id: str, db: AsyncSession = Depends(get_db)):
    from app.models.match import MatchResult
    result = await db.execute(
        select(MatchRun)
        .options(
            selectinload(MatchRun.results).selectinload(MatchResult.details)
        )
        .where(MatchRun.application_id == app_id)
        .order_by(MatchRun.created_at.desc())
    )
    return result.scalars().all()
