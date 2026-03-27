"""Integration tests: full matching scenarios against real lender data."""
import asyncio
from types import SimpleNamespace

import pytest

from app.engine.matcher import evaluate_lender


def make_app(**kwargs):
    defaults = {
        "fico_score": 720,
        "paynet_score": 680,
        "years_in_business": 5.0,
        "loan_amount": 100000,
        "business_state": "TX",
        "business_industry": "Construction",
        "business_industry_category": "construction",
        "is_us_citizen": True,
        "has_bankruptcy": False,
        "bankruptcy_discharge_years": None,
        "equipment_type": "Excavator",
        "equipment_category": "construction_heavy",
        "equipment_age_years": 3,
        "has_personal_guarantee": True,
        "is_homeowner": True,
        "revolving_utilization_pct": 30,
        "has_tax_liens": False,
        "has_judgements": False,
        "has_foreclosures": False,
        "has_repossessions": False,
        "has_collections_recent": False,
        "has_comparable_credit": True,
        "comparable_credit_amount": 80000,
        "is_private_party_sale": False,
        "is_sale_leaseback": False,
        "is_refinance": False,
        "has_medical_license": False,
        "medical_license_type": None,
        "industry_experience_years": 5,
        "down_payment_pct": 10,
        "annual_revenue": 500000,
        "num_trucks": 0,
        "is_startup": False,
        "has_cdl": False,
        "num_trade_lines": 5,
        "equipment_mileage": None,
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def make_lender(name, slug, programs, **kwargs):
    defaults = {
        "excluded_states": [],
        "excluded_industries": [],
        "excluded_equipment": [],
        "requires_us_citizen": False,
        "is_active": True,
    }
    defaults.update(kwargs)
    lender = SimpleNamespace(name=name, slug=slug, programs=programs, **defaults)
    return lender


def make_program(name, slug, tiers, **kwargs):
    defaults = {
        "program_type": "standard",
        "priority": 10,
        "eligibility_criteria": {},
        "is_active": True,
    }
    defaults.update(kwargs)
    return SimpleNamespace(name=name, slug=slug, tiers=tiers, **defaults)


def make_tier(name, rank, criteria, **kwargs):
    defaults = {"is_active": True, "rate_info": {}}
    defaults.update(kwargs)
    return SimpleNamespace(name=name, rank=rank, criteria=criteria, **defaults)


class TestStrongApplicant:
    """FICO 750, 5yr TIB, PayNet 700, $100K, construction, TX"""

    def test_matches_stearns_tier1(self):
        app = make_app(fico_score=750, paynet_score=700, years_in_business=5, loan_amount=100000)
        lender = make_lender(
            "Stearns Bank", "stearns",
            excluded_industries=["gaming_gambling", "restaurants"],
            programs=[
                make_program("Standard", "std",
                    eligibility_criteria={"requires_paynet": True, "requires_personal_guarantee": True},
                    tiers=[
                        make_tier("Tier 1", 1, {"min_fico": 725, "min_paynet": 685, "min_tib_years": 3, "no_bankruptcy": True, "max_bankruptcy_years": 7}),
                        make_tier("Tier 2", 2, {"min_fico": 710, "min_paynet": 675, "min_tib_years": 3, "no_bankruptcy": True, "max_bankruptcy_years": 7}),
                    ],
                ),
            ],
        )
        result = asyncio.get_event_loop().run_until_complete(evaluate_lender(app, lender))
        assert result["is_eligible"] is True
        assert result["best_tier_name"] == "Tier 1"
        assert result["fit_score"] > 50

    def test_matches_apex_a_rate(self):
        app = make_app(fico_score=750, paynet_score=700, years_in_business=5, loan_amount=100000)
        lender = make_lender(
            "Apex", "apex",
            excluded_states=["CA", "NV", "ND", "VT"],
            excluded_industries=["cannabis", "trucking"],
            programs=[
                make_program("Standard A", "std-a",
                    eligibility_criteria={"requires_personal_guarantee": True},
                    priority=10,
                    tiers=[
                        make_tier("A Rate", 1, {
                            "min_fico": 700, "min_paynet": 660, "min_tib_years": 5,
                            "min_loan_amount": 10000, "max_loan_amount": 500000,
                            "min_revolving_available_pct": 50, "max_collateral_age_years": 15,
                            "no_private_party_sale": True,
                        }),
                    ],
                ),
            ],
        )
        result = asyncio.get_event_loop().run_until_complete(evaluate_lender(app, lender))
        assert result["is_eligible"] is True
        assert result["best_tier_name"] == "A Rate"


class TestBorderlineApplicant:
    """FICO 680, 2yr TIB, gambling industry"""

    def test_rejected_by_stearns_for_industry(self):
        app = make_app(fico_score=680, years_in_business=2, business_industry_category="gaming_gambling")
        lender = make_lender(
            "Stearns Bank", "stearns",
            excluded_industries=["gaming_gambling"],
            programs=[
                make_program("Standard", "std",
                    eligibility_criteria={"requires_paynet": True, "requires_personal_guarantee": True},
                    tiers=[make_tier("Tier 3", 3, {"min_fico": 700, "min_paynet": 665, "min_tib_years": 2})],
                ),
            ],
        )
        result = asyncio.get_event_loop().run_until_complete(evaluate_lender(app, lender))
        assert result["is_eligible"] is False

    def test_rejected_by_advantage_for_low_fico(self):
        app = make_app(fico_score=650, years_in_business=2, loan_amount=50000)
        lender = make_lender(
            "Advantage+", "advantage",
            requires_us_citizen=True,
            programs=[
                make_program("Standard", "std",
                    eligibility_criteria={"requires_personal_guarantee": True},
                    tiers=[
                        make_tier("Standard", 1, {
                            "min_fico": 680, "min_tib_years": 3,
                            "min_loan_amount": 10000, "max_loan_amount": 75000,
                            "no_bankruptcy": True, "no_tax_liens": True,
                        }),
                    ],
                ),
            ],
        )
        result = asyncio.get_event_loop().run_until_complete(evaluate_lender(app, lender))
        assert result["is_eligible"] is False


class TestGeographicExclusion:
    def test_california_rejected_by_apex(self):
        app = make_app(business_state="CA")
        lender = make_lender(
            "Apex", "apex",
            excluded_states=["CA", "NV", "ND", "VT"],
            programs=[make_program("Std", "std", tiers=[
                make_tier("A", 1, {"min_fico": 700}),
            ])],
        )
        result = asyncio.get_event_loop().run_until_complete(evaluate_lender(app, lender))
        assert result["is_eligible"] is False
        assert "CA" in result["summary"] or "does not operate" in result["summary"]
