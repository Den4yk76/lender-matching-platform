from datetime import datetime

from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    # Business
    business_name: str
    business_industry: str | None = None
    business_industry_category: str | None = None
    business_state: str = Field(..., min_length=2, max_length=2)
    years_in_business: float | None = None
    annual_revenue: float | None = None
    business_entity_type: str | None = None
    num_trucks: int | None = None
    is_startup: bool = False
    has_physical_location: bool = True

    # Guarantor
    guarantor_name: str | None = None
    fico_score: int | None = Field(None, ge=300, le=850)
    fico_source: str | None = "equifax"
    has_personal_guarantee: bool = True
    is_homeowner: bool | None = None
    is_us_citizen: bool = True
    years_at_residence: float | None = None
    has_cdl: bool = False
    cdl_years: int | None = None
    industry_experience_years: float | None = None

    # Credit history
    has_bankruptcy: bool = False
    bankruptcy_discharge_years: int | None = None
    has_tax_liens: bool = False
    has_judgements: bool = False
    has_foreclosures: bool = False
    has_repossessions: bool = False
    has_collections_recent: bool = False
    revolving_utilization_pct: float | None = None
    revolving_debt_amount: float | None = None
    unsecured_debt_amount: float | None = None

    # Business credit
    paynet_score: int | None = Field(None, ge=0, le=999)
    has_comparable_credit: bool = False
    comparable_credit_amount: float | None = None
    num_trade_lines: int | None = None

    # Loan request
    loan_amount: float = Field(..., gt=0)
    loan_term_months: int | None = None
    equipment_type: str | None = None
    equipment_category: str | None = None
    equipment_year: int | None = None
    equipment_age_years: float | None = None
    equipment_mileage: int | None = None
    equipment_condition: str | None = None
    is_private_party_sale: bool = False
    is_sale_leaseback: bool = False
    is_refinance: bool = False
    has_medical_license: bool = False
    medical_license_type: str | None = None
    down_payment_pct: float | None = 0


class ApplicationUpdate(ApplicationCreate):
    business_name: str | None = None  # type: ignore[assignment]
    business_state: str | None = None  # type: ignore[assignment]
    loan_amount: float | None = None  # type: ignore[assignment]


class ApplicationResponse(BaseModel):
    id: str
    status: str
    business_name: str
    business_industry: str | None
    business_industry_category: str | None
    business_state: str
    years_in_business: float | None
    annual_revenue: float | None
    business_entity_type: str | None
    num_trucks: int | None
    is_startup: bool
    has_physical_location: bool
    guarantor_name: str | None
    fico_score: int | None
    fico_source: str | None
    has_personal_guarantee: bool
    is_homeowner: bool | None
    is_us_citizen: bool
    years_at_residence: float | None
    has_cdl: bool
    cdl_years: int | None
    industry_experience_years: float | None
    has_bankruptcy: bool
    bankruptcy_discharge_years: int | None
    has_tax_liens: bool
    has_judgements: bool
    has_foreclosures: bool
    has_repossessions: bool
    has_collections_recent: bool
    revolving_utilization_pct: float | None
    revolving_debt_amount: float | None
    unsecured_debt_amount: float | None
    paynet_score: int | None
    has_comparable_credit: bool
    comparable_credit_amount: float | None
    num_trade_lines: int | None
    loan_amount: float
    loan_term_months: int | None
    equipment_type: str | None
    equipment_category: str | None
    equipment_year: int | None
    equipment_age_years: float | None
    equipment_mileage: int | None
    equipment_condition: str | None
    is_private_party_sale: bool
    is_sale_leaseback: bool
    is_refinance: bool
    has_medical_license: bool
    medical_license_type: str | None
    down_payment_pct: float | None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
