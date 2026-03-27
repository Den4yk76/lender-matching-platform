from app.engine.evaluator import RuleResult


class PayNetEvaluator:
    rule_type = "paynet_minimum"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_paynet = criteria.get("min_paynet")
        if min_paynet is None:
            return None

        actual = app.paynet_score
        if actual is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Minimum PayNet Score",
                passed=False,
                expected_value=f"{min_paynet}+",
                actual_value="Not provided",
                message="PayNet score is required but was not provided",
            )

        passed = actual >= min_paynet
        margin = actual - min_paynet
        score = min(10.0, max(0.0, margin / 5.0)) if passed else 0.0

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Minimum PayNet Score",
            passed=passed,
            expected_value=f"{min_paynet}+",
            actual_value=str(actual),
            message=(
                f"PayNet score {actual} meets the minimum {min_paynet}"
                if passed
                else f"PayNet score {actual} does not meet the minimum {min_paynet} (short by {abs(margin)})"
            ),
            score_contribution=score,
        )
