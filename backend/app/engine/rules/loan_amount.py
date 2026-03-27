from app.engine.evaluator import RuleResult


class LoanAmountEvaluator:
    rule_type = "loan_amount_range"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        min_amt = criteria.get("min_loan_amount")
        max_amt = criteria.get("max_loan_amount")
        if min_amt is None and max_amt is None:
            return None

        actual = float(app.loan_amount)

        below_min = min_amt is not None and actual < min_amt
        above_max = max_amt is not None and actual > max_amt
        passed = not below_min and not above_max

        expected_parts = []
        if min_amt is not None:
            expected_parts.append(f"${min_amt:,.0f}")
        if max_amt is not None:
            expected_parts.append(f"${max_amt:,.0f}")
        expected = " - ".join(expected_parts)

        # Score: 10 points max, higher if closer to the middle of the range
        score = 0.0
        if passed and min_amt is not None and max_amt is not None:
            range_size = max_amt - min_amt
            if range_size > 0:
                distance_from_center = abs(actual - (min_amt + range_size / 2))
                score = max(0.0, 10.0 * (1 - distance_from_center / (range_size / 2)))
        elif passed:
            score = 5.0

        if below_min:
            msg = f"Loan amount ${actual:,.0f} is below the minimum ${min_amt:,.0f}"
        elif above_max:
            msg = f"Loan amount ${actual:,.0f} exceeds the maximum ${max_amt:,.0f}"
        else:
            msg = f"Loan amount ${actual:,.0f} is within the acceptable range ({expected})"

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Loan Amount Range",
            passed=passed,
            expected_value=expected,
            actual_value=f"${actual:,.0f}",
            message=msg,
            score_contribution=score,
        )
