from app.engine.evaluator import RuleResult


class FICOEvaluator:
    rule_type = "fico_minimum"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_fico = criteria.get("min_fico")
        if min_fico is None:
            return None

        actual = app.fico_score
        if actual is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Minimum FICO Score",
                passed=False,
                expected_value=f"{min_fico}+",
                actual_value="Not provided",
                message="FICO score is required but was not provided",
            )

        passed = actual >= min_fico
        margin = actual - min_fico
        score = min(15.0, max(0.0, margin / 5.0)) if passed else 0.0

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum FICO Score",
            passed=passed,
            expected_value=f"{min_fico}+",
            actual_value=str(actual),
            message=(
                f"FICO score {actual} meets the minimum {min_fico} (exceeds by {margin})"
                if passed
                else f"FICO score {actual} does not meet the minimum {min_fico} (short by {abs(margin)})"
            ),
            score_contribution=score,
        )
