from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.lender import new_uuid, utcnow


class MatchRun(Base):
    __tablename__ = "match_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    application_id: Mapped[str] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="pending")
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    application: Mapped["Application"] = relationship(back_populates="match_runs")
    results: Mapped[list["MatchResult"]] = relationship(
        back_populates="match_run", cascade="all, delete-orphan", lazy="selectin"
    )


class MatchResult(Base):
    __tablename__ = "match_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    match_run_id: Mapped[str] = mapped_column(
        ForeignKey("match_runs.id", ondelete="CASCADE"), nullable=False
    )
    lender_id: Mapped[str] = mapped_column(ForeignKey("lenders.id"), nullable=False)
    lender_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    best_program_name: Mapped[str | None] = mapped_column(String(255))
    best_tier_name: Mapped[str | None] = mapped_column(String(100))
    fit_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    summary: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    match_run: Mapped["MatchRun"] = relationship(back_populates="results")
    details: Mapped[list["MatchResultDetail"]] = relationship(
        back_populates="match_result", cascade="all, delete-orphan", lazy="selectin"
    )


class MatchResultDetail(Base):
    __tablename__ = "match_result_details"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    match_result_id: Mapped[str] = mapped_column(
        ForeignKey("match_results.id", ondelete="CASCADE"), nullable=False
    )
    rule_type: Mapped[str] = mapped_column(String(100), nullable=False)
    rule_label: Mapped[str] = mapped_column(String(255), nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    is_hard_fail: Mapped[bool] = mapped_column(Boolean, default=False)
    expected_value: Mapped[str | None] = mapped_column(String(255))
    actual_value: Mapped[str | None] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    score_contribution: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    match_result: Mapped["MatchResult"] = relationship(back_populates="details")


# Avoid circular import
from app.models.application import Application  # noqa: E402
