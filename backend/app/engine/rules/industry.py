from app.engine.evaluator import RuleResult


class IndustryEvaluator:
    rule_type = "industry_restriction"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        excluded = lender_context.get("excluded_industries", [])
        if not excluded:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Industry Eligibility",
                passed=True,
                expected_value="No restrictions",
                actual_value=app.business_industry_category or app.business_industry or "N/A",
                message="No industry restrictions for this lender",
                score_contribution=5.0,
            )

        category = (app.business_industry_category or "").lower()
        industry = (app.business_industry or "").lower()

        is_excluded = False
        matched_exclusion = None
        for exc in excluded:
            exc_lower = exc.lower()
            if exc_lower in category or exc_lower in industry or category in exc_lower:
                is_excluded = True
                matched_exclusion = exc
                break

        passed = not is_excluded

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Industry Eligibility",
            passed=passed,
            is_hard_fail=not passed,
            expected_value=f"Not in excluded list ({len(excluded)} industries)",
            actual_value=app.business_industry_category or app.business_industry or "N/A",
            message=(
                f"Industry is eligible"
                if passed
                else f"Industry '{matched_exclusion}' is excluded by this lender"
            ),
            score_contribution=5.0 if passed else 0.0,
        )
