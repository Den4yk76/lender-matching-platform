from datetime import datetime

from pydantic import BaseModel, Field


# --- Tier ---
class TierCriteria(BaseModel):
    min_fico: int | None = None
    min_paynet: int | None = None
    min_tib_years: float | None = None
    min_loan_amount: float | None = None
    max_loan_amount: float | None = None
    min_term_months: int | None = None
    max_term_months: int | None = None
    max_collateral_age_years: int | None = None
    requires_homeownership: bool | None = None
    requires_cdl: bool | None = None
    min_revolving_available_pct: float | None = None
    min_annual_revenue: float | None = None
    min_down_payment_pct: float | None = None
    no_bankruptcy: bool | None = None
    max_bankruptcy_years: int | None = None
    no_tax_liens: bool | None = None
    no_judgements: bool | None = None
    no_foreclosures: bool | None = None
    no_repossessions: bool | None = None
    no_collections_recent: bool | None = None
    comparable_credit_pct: float | None = None
    min_num_trucks: int | None = None
    min_industry_experience_years: float | None = None
    requires_medical_license: bool | None = None
    no_private_party_sale: bool | None = None
    no_sale_leaseback: bool | None = None
    no_refinance: bool | None = None
    is_startup_eligible: bool | None = True
    additional: dict | None = None


class TierCreate(BaseModel):
    name: str
    rank: int
    criteria: dict
    rate_info: dict | None = None
    is_active: bool = True


class TierUpdate(BaseModel):
    name: str | None = None
    rank: int | None = None
    criteria: dict | None = None
    rate_info: dict | None = None
    is_active: bool | None = None


class TierResponse(BaseModel):
    id: str
    program_id: str
    name: str
    rank: int
    criteria: dict
    rate_info: dict | None
    is_active: bool

    model_config = {"from_attributes": True}


# --- Program ---
class ProgramCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None
    program_type: str = "standard"
    eligibility_criteria: dict | None = None
    priority: int = 0
    is_active: bool = True
    tiers: list[TierCreate] | None = None


class ProgramUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    program_type: str | None = None
    eligibility_criteria: dict | None = None
    priority: int | None = None
    is_active: bool | None = None


class ProgramResponse(BaseModel):
    id: str
    lender_id: str
    name: str
    slug: str
    description: str | None
    program_type: str
    eligibility_criteria: dict | None
    priority: int
    is_active: bool
    tiers: list[TierResponse] = []

    model_config = {"from_attributes": True}


# --- Lender ---
class LenderCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None
    excluded_states: list[str] | None = None
    excluded_industries: list[str] | None = None
    excluded_equipment: list[str] | None = None
    requires_us_citizen: bool = False
    programs: list[ProgramCreate] | None = None


class LenderUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    excluded_states: list[str] | None = None
    excluded_industries: list[str] | None = None
    excluded_equipment: list[str] | None = None
    requires_us_citizen: bool | None = None
    is_active: bool | None = None


class LenderResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    is_active: bool
    excluded_states: list | None
    excluded_industries: list | None
    excluded_equipment: list | None
    requires_us_citizen: bool
    programs: list[ProgramResponse] = []
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class LenderSummaryResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    is_active: bool
    program_count: int = 0

    model_config = {"from_attributes": True}
