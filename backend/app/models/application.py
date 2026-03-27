from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.lender import new_uuid, utcnow


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    status: Mapped[str] = mapped_column(String(20), default="draft")

    # Business / Borrower
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    business_industry: Mapped[str | None] = mapped_column(String(255))
    business_industry_category: Mapped[str | None] = mapped_column(String(100))
    business_state: Mapped[str] = mapped_column(String(2), nullable=False)
    years_in_business: Mapped[float | None] = mapped_column(Numeric(5, 1))
    annual_revenue: Mapped[float | None] = mapped_column(Numeric(15, 2))
    business_entity_type: Mapped[str | None] = mapped_column(String(50))
    num_trucks: Mapped[int | None] = mapped_column(Integer)
    is_startup: Mapped[bool] = mapped_column(Boolean, default=False)
    has_physical_location: Mapped[bool] = mapped_column(Boolean, default=True)

    # Personal Guarantor
    guarantor_name: Mapped[str | None] = mapped_column(String(255))
    fico_score: Mapped[int | None] = mapped_column(Integer)
    fico_source: Mapped[str | None] = mapped_column(String(20), default="equifax")
    has_personal_guarantee: Mapped[bool] = mapped_column(Boolean, default=True)
    is_homeowner: Mapped[bool | None] = mapped_column(Boolean)
    is_us_citizen: Mapped[bool] = mapped_column(Boolean, default=True)
    years_at_residence: Mapped[float | None] = mapped_column(Numeric(5, 1))
    has_cdl: Mapped[bool] = mapped_column(Boolean, default=False)
    cdl_years: Mapped[int | None] = mapped_column(Integer)
    industry_experience_years: Mapped[float | None] = mapped_column(Numeric(5, 1))

    # Credit History
    has_bankruptcy: Mapped[bool] = mapped_column(Boolean, default=False)
    bankruptcy_discharge_years: Mapped[int | None] = mapped_column(Integer)
    has_tax_liens: Mapped[bool] = mapped_column(Boolean, default=False)
    has_judgements: Mapped[bool] = mapped_column(Boolean, default=False)
    has_foreclosures: Mapped[bool] = mapped_column(Boolean, default=False)
    has_repossessions: Mapped[bool] = mapped_column(Boolean, default=False)
    has_collections_recent: Mapped[bool] = mapped_column(Boolean, default=False)
    revolving_utilization_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))
    revolving_debt_amount: Mapped[float | None] = mapped_column(Numeric(15, 2))
    unsecured_debt_amount: Mapped[float | None] = mapped_column(Numeric(15, 2))

    # Business Credit
    paynet_score: Mapped[int | None] = mapped_column(Integer)
    has_comparable_credit: Mapped[bool] = mapped_column(Boolean, default=False)
    comparable_credit_amount: Mapped[float | None] = mapped_column(Numeric(15, 2))
    num_trade_lines: Mapped[int | None] = mapped_column(Integer)

    # Loan Request
    loan_amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    loan_term_months: Mapped[int | None] = mapped_column(Integer)
    equipment_type: Mapped[str | None] = mapped_column(String(255))
    equipment_category: Mapped[str | None] = mapped_column(String(100))
    equipment_year: Mapped[int | None] = mapped_column(Integer)
    equipment_age_years: Mapped[float | None] = mapped_column(Numeric(5, 1))
    equipment_mileage: Mapped[int | None] = mapped_column(Integer)
    equipment_condition: Mapped[str | None] = mapped_column(String(20))
    is_private_party_sale: Mapped[bool] = mapped_column(Boolean, default=False)
    is_sale_leaseback: Mapped[bool] = mapped_column(Boolean, default=False)
    is_refinance: Mapped[bool] = mapped_column(Boolean, default=False)
    has_medical_license: Mapped[bool] = mapped_column(Boolean, default=False)
    medical_license_type: Mapped[str | None] = mapped_column(String(20))
    down_payment_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    match_runs: Mapped[list["MatchRun"]] = relationship(
        back_populates="application", cascade="all, delete-orphan", lazy="selectin"
    )


# Avoid circular import
from app.models.match import MatchRun  # noqa: E402
