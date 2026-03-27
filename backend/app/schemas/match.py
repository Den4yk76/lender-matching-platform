from datetime import datetime

from pydantic import BaseModel


class MatchResultDetailResponse(BaseModel):
    id: str
    rule_type: str
    rule_label: str
    passed: bool
    is_hard_fail: bool
    expected_value: str | None
    actual_value: str | None
    message: str
    score_contribution: float
    sort_order: int

    model_config = {"from_attributes": True}


class MatchResultResponse(BaseModel):
    id: str
    lender_id: str
    lender_name: str
    is_eligible: bool
    best_program_name: str | None
    best_tier_name: str | None
    fit_score: int
    summary: str | None
    details: list[MatchResultDetailResponse] = []

    model_config = {"from_attributes": True}


class MatchRunResponse(BaseModel):
    id: str
    application_id: str
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    results: list[MatchResultResponse] = []
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class MatchTriggerResponse(BaseModel):
    match_run_id: str
    status: str
    message: str
