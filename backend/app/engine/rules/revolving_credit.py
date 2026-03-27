from app.engine.evaluator import RuleResult


class RevolvingCreditEvaluator:
    rule_type = "revolving_credit"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_available_pct = criteria.get("min_revolving_available_pct")
        if min_available_pct is None:
            return None

        utilization = float(app.revolving_utilization_pct) if app.revolving_utilization_pct is not None else None
        available_pct = (100 - utilization) if utilization is not None else None

        if available_pct is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Revolving Credit Availability",
                passed=False,
                expected_value=f"{min_available_pct}%+ available",
                actual_value="Not provided",
                message="Revolving credit utilization data not provided",
                score_contribution=0.0,
            )

        passed = available_pct >= min_available_pct

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Revolving Credit Availability",
            passed=passed,
            expected_value=f"{min_available_pct}%+ available",
            actual_value=f"{available_pct:.0f}% available",
            message=(
                f"{available_pct:.0f}% revolving credit available meets the {min_available_pct}% requirement"
                if passed
                else f"Only {available_pct:.0f}% revolving credit available, requires {min_available_pct}%"
            ),
            score_contribution=3.0 if passed else 0.0,
        )
