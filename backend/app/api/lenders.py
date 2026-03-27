from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.lender import Lender, LenderProgram, LenderTier
from app.schemas.lender import (
    LenderCreate,
    LenderResponse,
    LenderUpdate,
    ProgramCreate,
    ProgramResponse,
    ProgramUpdate,
    TierCreate,
    TierResponse,
    TierUpdate,
)

router = APIRouter(prefix="/lenders", tags=["lenders"])


@router.get("", response_model=list[LenderResponse])
async def list_lenders(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Lender)
        .options(selectinload(Lender.programs).selectinload(LenderProgram.tiers))
        .order_by(Lender.name)
    )
    return result.scalars().all()


@router.get("/{lender_id}", response_model=LenderResponse)
async def get_lender(lender_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Lender)
        .options(selectinload(Lender.programs).selectinload(LenderProgram.tiers))
        .where(Lender.id == lender_id)
    )
    lender = result.scalar_one_or_none()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    return lender


@router.post("", response_model=LenderResponse, status_code=201)
async def create_lender(data: LenderCreate, db: AsyncSession = Depends(get_db)):
    lender = Lender(
        name=data.name,
        slug=data.slug,
        description=data.description,
        excluded_states=data.excluded_states or [],
        excluded_industries=data.excluded_industries or [],
        excluded_equipment=data.excluded_equipment or [],
        requires_us_citizen=data.requires_us_citizen,
    )
    if data.programs:
        for prog_data in data.programs:
            program = LenderProgram(
                name=prog_data.name,
                slug=prog_data.slug,
                description=prog_data.description,
                program_type=prog_data.program_type,
                eligibility_criteria=prog_data.eligibility_criteria or {},
                priority=prog_data.priority,
                is_active=prog_data.is_active,
            )
            if prog_data.tiers:
                for tier_data in prog_data.tiers:
                    tier = LenderTier(
                        name=tier_data.name,
                        rank=tier_data.rank,
                        criteria=tier_data.criteria,
                        rate_info=tier_data.rate_info or {},
                        is_active=tier_data.is_active,
                    )
                    program.tiers.append(tier)
            lender.programs.append(program)
    db.add(lender)
    await db.commit()
    await db.refresh(lender)
    return lender


@router.put("/{lender_id}", response_model=LenderResponse)
async def update_lender(lender_id: str, data: LenderUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Lender)
        .options(selectinload(Lender.programs).selectinload(LenderProgram.tiers))
        .where(Lender.id == lender_id)
    )
    lender = result.scalar_one_or_none()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lender, key, value)
    await db.commit()
    await db.refresh(lender)
    return lender


@router.delete("/{lender_id}", status_code=204)
async def delete_lender(lender_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lender).where(Lender.id == lender_id))
    lender = result.scalar_one_or_none()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    await db.delete(lender)
    await db.commit()


# --- Programs ---
@router.post("/{lender_id}/programs", response_model=ProgramResponse, status_code=201)
async def create_program(lender_id: str, data: ProgramCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lender).where(Lender.id == lender_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Lender not found")
    program = LenderProgram(
        lender_id=lender_id,
        name=data.name,
        slug=data.slug,
        description=data.description,
        program_type=data.program_type,
        eligibility_criteria=data.eligibility_criteria or {},
        priority=data.priority,
        is_active=data.is_active,
    )
    if data.tiers:
        for tier_data in data.tiers:
            program.tiers.append(LenderTier(
                name=tier_data.name,
                rank=tier_data.rank,
                criteria=tier_data.criteria,
                rate_info=tier_data.rate_info or {},
                is_active=tier_data.is_active,
            ))
    db.add(program)
    await db.commit()
    await db.refresh(program)
    return program


@router.put("/programs/{program_id}", response_model=ProgramResponse)
async def update_program(program_id: str, data: ProgramUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LenderProgram)
        .options(selectinload(LenderProgram.tiers))
        .where(LenderProgram.id == program_id)
    )
    program = result.scalar_one_or_none()
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(program, key, value)
    await db.commit()
    await db.refresh(program)
    return program


@router.delete("/programs/{program_id}", status_code=204)
async def delete_program(program_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LenderProgram).where(LenderProgram.id == program_id))
    program = result.scalar_one_or_none()
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    await db.delete(program)
    await db.commit()


# --- Tiers ---
@router.post("/programs/{program_id}/tiers", response_model=TierResponse, status_code=201)
async def create_tier(program_id: str, data: TierCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LenderProgram).where(LenderProgram.id == program_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Program not found")
    tier = LenderTier(
        program_id=program_id,
        name=data.name,
        rank=data.rank,
        criteria=data.criteria,
        rate_info=data.rate_info or {},
        is_active=data.is_active,
    )
    db.add(tier)
    await db.commit()
    await db.refresh(tier)
    return tier


@router.put("/tiers/{tier_id}", response_model=TierResponse)
async def update_tier(tier_id: str, data: TierUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LenderTier).where(LenderTier.id == tier_id))
    tier = result.scalar_one_or_none()
    if not tier:
        raise HTTPException(status_code=404, detail="Tier not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(tier, key, value)
    await db.commit()
    await db.refresh(tier)
    return tier


@router.delete("/tiers/{tier_id}", status_code=204)
async def delete_tier(tier_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LenderTier).where(LenderTier.id == tier_id))
    tier = result.scalar_one_or_none()
    if not tier:
        raise HTTPException(status_code=404, detail="Tier not found")
    await db.delete(tier)
    await db.commit()
