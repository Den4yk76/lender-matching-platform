from app.engine.evaluator import RuleResult


class CitizenshipEvaluator:
    rule_type = "citizenship_requirement"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        requires_us_citizen = lender_context.get("requires_us_citizen", False)
        if not requires_us_citizen:
            return None

        is_citizen = app.is_us_citizen
        passed = bool(is_citizen)

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="US Citizenship Required",
            passed=passed,
            is_hard_fail=not passed,
            expected_value="US Citizen",
            actual_value="US Citizen" if is_citizen else "Non-US Citizen",
            message=(
                "Applicant is a US citizen"
                if passed
                else "Lender requires US citizenship"
            ),
            score_contribution=2.0 if passed else 0.0,
        )
