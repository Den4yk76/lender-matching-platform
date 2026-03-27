"""
Registry of all rule evaluators.
Adding a new rule type: create evaluator class, add to EVALUATORS list.
"""

from app.engine.rules.fico import FICOEvaluator
from app.engine.rules.paynet import PayNetEvaluator
from app.engine.rules.tib import TimeInBusinessEvaluator
from app.engine.rules.loan_amount import LoanAmountEvaluator
from app.engine.rules.geographic import GeographicEvaluator
from app.engine.rules.industry import IndustryEvaluator
from app.engine.rules.equipment import EquipmentEvaluator
from app.engine.rules.bankruptcy import BankruptcyEvaluator
from app.engine.rules.credit_history import CreditHistoryEvaluator
from app.engine.rules.citizenship import CitizenshipEvaluator
from app.engine.rules.homeownership import HomeownershipEvaluator
from app.engine.rules.comparable_credit import ComparableCreditEvaluator
from app.engine.rules.revolving_credit import RevolvingCreditEvaluator
from app.engine.rules.special_rules import (
    PrivatePartySaleEvaluator,
    SaleLeasebackEvaluator,
    RefinanceEvaluator,
    MedicalLicenseEvaluator,
    IndustryExperienceEvaluator,
    DownPaymentEvaluator,
    AnnualRevenueEvaluator,
    NumTrucksEvaluator,
)

# Global-level evaluators (run once per lender, before program/tier matching)
GLOBAL_EVALUATORS = [
    GeographicEvaluator(),
    IndustryEvaluator(),
    CitizenshipEvaluator(),
]

# Tier-level evaluators (run for each tier to check qualification)
TIER_EVALUATORS = [
    FICOEvaluator(),
    PayNetEvaluator(),
    TimeInBusinessEvaluator(),
    LoanAmountEvaluator(),
    EquipmentEvaluator(),
    BankruptcyEvaluator(),
    HomeownershipEvaluator(),
    ComparableCreditEvaluator(),
    RevolvingCreditEvaluator(),
    PrivatePartySaleEvaluator(),
    SaleLeasebackEvaluator(),
    RefinanceEvaluator(),
    MedicalLicenseEvaluator(),
    IndustryExperienceEvaluator(),
    DownPaymentEvaluator(),
    AnnualRevenueEvaluator(),
    NumTrucksEvaluator(),
]

# Special: CreditHistoryEvaluator returns a list
CREDIT_HISTORY_EVALUATOR = CreditHistoryEvaluator()
