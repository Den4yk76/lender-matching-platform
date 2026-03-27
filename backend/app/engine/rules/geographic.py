from app.engine.evaluator import RuleResult


class GeographicEvaluator:
    rule_type = "geographic_restriction"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        excluded_states = lender_context.get("excluded_states", [])
        if not excluded_states:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Geographic Eligibility",
                passed=True,
                expected_value="No restrictions",
                actual_value=app.business_state,
                message=f"State {app.business_state} has no geographic restrictions",
                score_contribution=5.0,
            )

        state = app.business_state.upper() if app.business_state else ""
        passed = state not in [s.upper() for s in excluded_states]

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Geographic Eligibility",
            passed=passed,
            is_hard_fail=not passed,
            expected_value=f"Not in: {', '.join(excluded_states)}",
            actual_value=state,
            message=(
                f"State {state} is eligible"
                if passed
                else f"Lender does not operate in {state}"
            ),
            score_contribution=5.0 if passed else 0.0,
        )
