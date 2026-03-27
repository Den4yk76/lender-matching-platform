import asyncio
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import async_session
from app.models.application import Application
from app.models.lender import Lender, LenderProgram, LenderTier
from app.models.match import MatchResult, MatchResultDetail, MatchRun
from app.engine.matcher import evaluate_lender


async def run_matching(match_run_id: str, application_id: str):
    async with async_session() as db:
        try:
            # Update run status
            run_result = await db.execute(select(MatchRun).where(MatchRun.id == match_run_id))
            match_run = run_result.scalar_one()
            match_run.status = "running"
            match_run.started_at = datetime.now(timezone.utc)
            await db.commit()

            # Load application
            app_result = await db.execute(select(Application).where(Application.id == application_id))
            application = app_result.scalar_one()

            # Load all active lenders with programs and tiers
            lender_result = await db.execute(
                select(Lender)
                .options(selectinload(Lender.programs).selectinload(LenderProgram.tiers))
                .where(Lender.is_active == True)
            )
            lenders = lender_result.scalars().all()

            # Evaluate each lender in parallel
            tasks = [evaluate_lender(application, lender) for lender in lenders]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Persist results
            for lender, result in zip(lenders, results):
                if isinstance(result, Exception):
                    match_result = MatchResult(
                        match_run_id=match_run_id,
                        lender_id=lender.id,
                        lender_name=lender.name,
                        is_eligible=False,
                        fit_score=0,
                        summary=f"Error evaluating: {str(result)}",
                    )
                else:
                    match_result = MatchResult(
                        match_run_id=match_run_id,
                        lender_id=lender.id,
                        lender_name=lender.name,
                        is_eligible=result["is_eligible"],
                        best_program_name=result.get("best_program_name"),
                        best_tier_name=result.get("best_tier_name"),
                        fit_score=result["fit_score"],
                        summary=result.get("summary", ""),
                    )
                    for i, detail in enumerate(result.get("details", [])):
                        match_result.details.append(MatchResultDetail(
                            rule_type=detail["rule_type"],
                            rule_label=detail["rule_label"],
                            passed=detail["passed"],
                            is_hard_fail=detail.get("is_hard_fail", False),
                            expected_value=detail.get("expected_value"),
                            actual_value=detail.get("actual_value"),
                            message=detail["message"],
                            score_contribution=detail.get("score_contribution", 0),
                            sort_order=i,
                        ))
                db.add(match_result)

            # Mark run complete
            match_run.status = "completed"
            match_run.completed_at = datetime.now(timezone.utc)
            application.status = "completed"
            await db.commit()

        except Exception as e:
            # Mark run as failed
            async with async_session() as error_db:
                run_result = await error_db.execute(select(MatchRun).where(MatchRun.id == match_run_id))
                match_run = run_result.scalar_one()
                match_run.status = "failed"
                match_run.error_message = str(e)
                match_run.completed_at = datetime.now(timezone.utc)

                app_result = await error_db.execute(select(Application).where(Application.id == application_id))
                app = app_result.scalar_one()
                app.status = "error"
                await error_db.commit()
