from app.engine.evaluator import RuleResult


class TimeInBusinessEvaluator:
    rule_type = "time_in_business"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_tib = criteria.get("min_tib_years")
        if min_tib is None:
            return None

        actual = float(app.years_in_business) if app.years_in_business is not None else None
        if actual is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Minimum Time in Business",
                passed=False,
                expected_value=f"{min_tib}+ years",
                actual_value="Not provided",
                message="Time in business is required but was not provided",
            )

        passed = actual >= min_tib
        margin = actual - min_tib
        score = min(10.0, max(0.0, margin / 1.0)) if passed else 0.0

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum Time in Business",
            passed=passed,
            expected_value=f"{min_tib}+ years",
            actual_value=f"{actual} years",
            message=(
                f"{actual} years in business meets the minimum {min_tib} years"
                if passed
                else f"{actual} years in business does not meet the minimum {min_tib} years"
            ),
            score_contribution=score,
        )
