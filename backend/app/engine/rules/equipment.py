from app.engine.evaluator import RuleResult


class EquipmentEvaluator:
    rule_type = "equipment_restriction"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        excluded = lender_context.get("excluded_equipment", [])
        max_age = criteria.get("max_collateral_age_years")

        results = []

        # Check equipment exclusions
        if excluded:
            eq_type = (app.equipment_type or "").lower()
            eq_category = (app.equipment_category or "").lower()
            is_excluded = False
            matched = None
            for exc in excluded:
                exc_lower = exc.lower()
                if exc_lower in eq_type or exc_lower in eq_category:
                    is_excluded = True
                    matched = exc
                    break

            if is_excluded:
                return RuleResult(
                    rule_type=self.rule_type,
                    rule_label="Equipment Eligibility",
                    passed=False,
                    is_hard_fail=True,
                    expected_value=f"Not in excluded list",
                    actual_value=app.equipment_type or app.equipment_category or "N/A",
                    message=f"Equipment type '{matched}' is excluded by this lender",
                    score_contribution=0.0,
                )

        # Check collateral age
        if max_age is not None:
            age = float(app.equipment_age_years) if app.equipment_age_years else None
            if age is not None and age > max_age:
                return RuleResult(
                    rule_type=self.rule_type,
                    rule_label="Equipment Eligibility",
                    passed=False,
                    expected_value=f"Max {max_age} years old",
                    actual_value=f"{age} years old",
                    message=f"Equipment age {age} years exceeds maximum {max_age} years",
                    score_contribution=0.0,
                )

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Equipment Eligibility",
            passed=True,
            expected_value="Eligible",
            actual_value=app.equipment_type or "N/A",
            message="Equipment meets eligibility requirements",
            score_contribution=5.0,
        )
