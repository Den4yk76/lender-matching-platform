from app.engine.evaluator import RuleResult


class HomeownershipEvaluator:
    rule_type = "homeownership"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        requires_homeownership = criteria.get("requires_homeownership", False)
        if not requires_homeownership:
            return None

        is_homeowner = app.is_homeowner
        passed = bool(is_homeowner)

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Homeownership Required",
            passed=passed,
            expected_value="Must be homeowner",
            actual_value="Homeowner" if is_homeowner else "Not a homeowner",
            message=(
                "Applicant is a homeowner"
                if passed
                else "This program requires homeownership"
            ),
            score_contribution=3.0 if passed else 0.0,
        )
