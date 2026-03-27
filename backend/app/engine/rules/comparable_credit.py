from app.engine.evaluator import RuleResult


class ComparableCreditEvaluator:
    rule_type = "comparable_credit"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        required_pct = criteria.get("comparable_credit_pct")
        if required_pct is None:
            return None

        loan_amount = float(app.loan_amount)
        required_amount = loan_amount * (required_pct / 100)

        comp_amount = float(app.comparable_credit_amount) if app.comparable_credit_amount else 0.0
        has_comp = app.has_comparable_credit

        if not has_comp or comp_amount < required_amount:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Comparable Credit",
                passed=False,
                expected_value=f"{required_pct}% of loan (${required_amount:,.0f})",
                actual_value=f"${comp_amount:,.0f}" if has_comp else "None reported",
                message=(
                    f"Comparable credit ${comp_amount:,.0f} is below the required "
                    f"{required_pct}% of loan amount (${required_amount:,.0f})"
                ),
                score_contribution=0.0,
            )

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Comparable Credit",
            passed=True,
            expected_value=f"{required_pct}% of loan (${required_amount:,.0f})",
            actual_value=f"${comp_amount:,.0f}",
            message=f"Comparable credit ${comp_amount:,.0f} meets the requirement",
            score_contribution=5.0,
        )
