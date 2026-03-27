"""Special rule evaluators for lender-specific requirements."""
from app.engine.evaluator import RuleResult


class PrivatePartySaleEvaluator:
    rule_type = "private_party_sale"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        no_pps = criteria.get("no_private_party_sale", False)
        if not no_pps:
            return None
        is_pps = app.is_private_party_sale
        passed = not is_pps
        return RuleResult(
            rule_type=self.rule_type,
            rule_label="No Private Party Sales",
            passed=passed,
            is_hard_fail=not passed,
            expected_value="No private party sales",
            actual_value="Private party sale" if is_pps else "Dealer/standard sale",
            message="Not a private party sale" if passed else "Private party sales are not accepted",
            score_contribution=2.0 if passed else 0.0,
        )


class SaleLeasebackEvaluator:
    rule_type = "sale_leaseback"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        no_slb = criteria.get("no_sale_leaseback", False)
        if not no_slb:
            return None
        is_slb = app.is_sale_leaseback
        passed = not is_slb
        return RuleResult(
            rule_type=self.rule_type,
            rule_label="No Sale-Leaseback",
            passed=passed,
            is_hard_fail=not passed,
            expected_value="No sale-leaseback",
            actual_value="Sale-leaseback" if is_slb else "Standard transaction",
            message="Not a sale-leaseback" if passed else "Sale-leaseback transactions are not accepted",
            score_contribution=2.0 if passed else 0.0,
        )


class RefinanceEvaluator:
    rule_type = "refinance"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        no_refi = criteria.get("no_refinance", False)
        if not no_refi:
            return None
        is_refi = app.is_refinance
        passed = not is_refi
        return RuleResult(
            rule_type=self.rule_type,
            rule_label="No Refinance",
            passed=passed,
            is_hard_fail=not passed,
            expected_value="No refinance",
            actual_value="Refinance" if is_refi else "New financing",
            message="Not a refinance" if passed else "Refinance transactions are not accepted",
            score_contribution=2.0 if passed else 0.0,
        )


class MedicalLicenseEvaluator:
    rule_type = "medical_license"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        requires_medical = criteria.get("requires_medical_license", False)
        if not requires_medical:
            return None

        has_license = app.has_medical_license
        license_type = app.medical_license_type or "None"
        valid_types = ["MD", "DO", "DMD", "DDS", "OD", "DPM", "DVM", "VMD"]

        passed = has_license and license_type.upper() in valid_types

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Medical License Required",
            passed=passed,
            expected_value=f"Licensed: {', '.join(valid_types)}",
            actual_value=license_type if has_license else "No license",
            message=(
                f"Licensed {license_type} qualifies for medical program"
                if passed
                else "Medical program requires a licensed medical practitioner"
            ),
            score_contribution=5.0 if passed else 0.0,
        )


class IndustryExperienceEvaluator:
    rule_type = "industry_experience"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_exp = criteria.get("min_industry_experience_years")
        if min_exp is None:
            return None

        actual = float(app.industry_experience_years) if app.industry_experience_years else None
        # Fall back to years in business if industry experience not specified
        if actual is None and app.years_in_business:
            actual = float(app.years_in_business)

        if actual is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Minimum Industry Experience",
                passed=False,
                expected_value=f"{min_exp}+ years",
                actual_value="Not provided",
                message="Industry experience is required but was not provided",
            )

        passed = actual >= min_exp
        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum Industry Experience",
            passed=passed,
            expected_value=f"{min_exp}+ years",
            actual_value=f"{actual} years",
            message=(
                f"{actual} years of industry experience meets the {min_exp}-year requirement"
                if passed
                else f"{actual} years of industry experience is below the {min_exp}-year requirement"
            ),
            score_contribution=3.0 if passed else 0.0,
        )


class DownPaymentEvaluator:
    rule_type = "down_payment"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_dp = criteria.get("min_down_payment_pct")
        if min_dp is None:
            return None

        actual = float(app.down_payment_pct) if app.down_payment_pct is not None else 0.0
        passed = actual >= min_dp

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum Down Payment",
            passed=passed,
            expected_value=f"{min_dp}%+",
            actual_value=f"{actual}%",
            message=(
                f"Down payment {actual}% meets the minimum {min_dp}%"
                if passed
                else f"Down payment {actual}% is below the minimum {min_dp}%"
            ),
            score_contribution=2.0 if passed else 0.0,
        )


class AnnualRevenueEvaluator:
    rule_type = "annual_revenue"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_revenue = criteria.get("min_annual_revenue")
        if min_revenue is None:
            return None

        actual = float(app.annual_revenue) if app.annual_revenue else None
        if actual is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Minimum Annual Revenue",
                passed=False,
                expected_value=f"${min_revenue:,.0f}+",
                actual_value="Not provided",
                message="Annual revenue data is required but was not provided",
            )

        passed = actual >= min_revenue
        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum Annual Revenue",
            passed=passed,
            expected_value=f"${min_revenue:,.0f}+",
            actual_value=f"${actual:,.0f}",
            message=(
                f"Annual revenue ${actual:,.0f} meets the minimum ${min_revenue:,.0f}"
                if passed
                else f"Annual revenue ${actual:,.0f} is below the minimum ${min_revenue:,.0f}"
            ),
            score_contribution=5.0 if passed else 0.0,
        )


class NumTrucksEvaluator:
    rule_type = "num_trucks"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_trucks = criteria.get("min_num_trucks")
        if min_trucks is None:
            return None

        actual = app.num_trucks or 0
        passed = actual >= min_trucks

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum Fleet Size",
            passed=passed,
            expected_value=f"{min_trucks}+ trucks",
            actual_value=f"{actual} trucks",
            message=(
                f"Fleet of {actual} trucks meets the minimum {min_trucks}"
                if passed
                else f"Fleet of {actual} trucks is below the minimum {min_trucks} required"
            ),
            score_contribution=3.0 if passed else 0.0,
        )
