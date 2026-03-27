"""Unit tests for individual rule evaluators."""
from types import SimpleNamespace

from app.engine.rules.fico import FICOEvaluator
from app.engine.rules.paynet import PayNetEvaluator
from app.engine.rules.tib import TimeInBusinessEvaluator
from app.engine.rules.loan_amount import LoanAmountEvaluator
from app.engine.rules.geographic import GeographicEvaluator
from app.engine.rules.industry import IndustryEvaluator
from app.engine.rules.bankruptcy import BankruptcyEvaluator
from app.engine.rules.citizenship import CitizenshipEvaluator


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


class TestFICOEvaluator:
    evaluator = FICOEvaluator()

    def test_passes_when_above_minimum(self):
        app = make_app(fico_score=750)
        result = self.evaluator.evaluate(app, {"min_fico": 700}, {})
        assert result.passed is True
        assert result.score_contribution > 0

    def test_fails_when_below_minimum(self):
        app = make_app(fico_score=650)
        result = self.evaluator.evaluate(app, {"min_fico": 700}, {})
        assert result.passed is False

    def test_returns_none_when_no_criteria(self):
        app = make_app(fico_score=700)
        result = self.evaluator.evaluate(app, {}, {})
        assert result is None

    def test_fails_when_score_not_provided(self):
        app = make_app(fico_score=None)
        result = self.evaluator.evaluate(app, {"min_fico": 700}, {})
        assert result.passed is False


class TestPayNetEvaluator:
    evaluator = PayNetEvaluator()

    def test_passes(self):
        app = make_app(paynet_score=700)
        result = self.evaluator.evaluate(app, {"min_paynet": 660}, {})
        assert result.passed is True

    def test_fails(self):
        app = make_app(paynet_score=640)
        result = self.evaluator.evaluate(app, {"min_paynet": 660}, {})
        assert result.passed is False


class TestTimeInBusinessEvaluator:
    evaluator = TimeInBusinessEvaluator()

    def test_passes(self):
        app = make_app(years_in_business=5)
        result = self.evaluator.evaluate(app, {"min_tib_years": 3}, {})
        assert result.passed is True

    def test_fails(self):
        app = make_app(years_in_business=1)
        result = self.evaluator.evaluate(app, {"min_tib_years": 3}, {})
        assert result.passed is False


class TestLoanAmountEvaluator:
    evaluator = LoanAmountEvaluator()

    def test_within_range(self):
        app = make_app(loan_amount=50000)
        result = self.evaluator.evaluate(app, {"min_loan_amount": 10000, "max_loan_amount": 100000}, {})
        assert result.passed is True

    def test_below_minimum(self):
        app = make_app(loan_amount=5000)
        result = self.evaluator.evaluate(app, {"min_loan_amount": 10000, "max_loan_amount": 100000}, {})
        assert result.passed is False

    def test_above_maximum(self):
        app = make_app(loan_amount=200000)
        result = self.evaluator.evaluate(app, {"min_loan_amount": 10000, "max_loan_amount": 100000}, {})
        assert result.passed is False


class TestGeographicEvaluator:
    evaluator = GeographicEvaluator()

    def test_passes_when_not_excluded(self):
        app = make_app(business_state="TX")
        result = self.evaluator.evaluate(app, {}, {"excluded_states": ["CA", "NV"]})
        assert result.passed is True

    def test_fails_when_excluded(self):
        app = make_app(business_state="CA")
        result = self.evaluator.evaluate(app, {}, {"excluded_states": ["CA", "NV"]})
        assert result.passed is False
        assert result.is_hard_fail is True


class TestIndustryEvaluator:
    evaluator = IndustryEvaluator()

    def test_passes(self):
        app = make_app(business_industry_category="construction")
        result = self.evaluator.evaluate(app, {}, {"excluded_industries": ["gambling", "cannabis"]})
        assert result.passed is True

    def test_fails(self):
        app = make_app(business_industry_category="cannabis")
        result = self.evaluator.evaluate(app, {}, {"excluded_industries": ["cannabis"]})
        assert result.passed is False
        assert result.is_hard_fail is True


class TestBankruptcyEvaluator:
    evaluator = BankruptcyEvaluator()

    def test_no_bankruptcy_passes(self):
        app = make_app(has_bankruptcy=False)
        result = self.evaluator.evaluate(app, {"no_bankruptcy": True}, {})
        assert result.passed is True

    def test_has_bankruptcy_fails_when_no_bk_allowed(self):
        app = make_app(has_bankruptcy=True, bankruptcy_discharge_years=None)
        result = self.evaluator.evaluate(app, {"no_bankruptcy": True}, {})
        assert result.passed is False

    def test_old_bankruptcy_passes_with_max_years(self):
        app = make_app(has_bankruptcy=True, bankruptcy_discharge_years=10)
        result = self.evaluator.evaluate(app, {"no_bankruptcy": True, "max_bankruptcy_years": 7}, {})
        assert result.passed is True

    def test_recent_bankruptcy_fails_with_max_years(self):
        app = make_app(has_bankruptcy=True, bankruptcy_discharge_years=3)
        result = self.evaluator.evaluate(app, {"no_bankruptcy": True, "max_bankruptcy_years": 7}, {})
        assert result.passed is False


class TestCitizenshipEvaluator:
    evaluator = CitizenshipEvaluator()

    def test_citizen_passes(self):
        app = make_app(is_us_citizen=True)
        result = self.evaluator.evaluate(app, {}, {"requires_us_citizen": True})
        assert result.passed is True

    def test_non_citizen_fails(self):
        app = make_app(is_us_citizen=False)
        result = self.evaluator.evaluate(app, {}, {"requires_us_citizen": True})
        assert result.passed is False

    def test_returns_none_when_not_required(self):
        app = make_app(is_us_citizen=False)
        result = self.evaluator.evaluate(app, {}, {"requires_us_citizen": False})
        assert result is None
