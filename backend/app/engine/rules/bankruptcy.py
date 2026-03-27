from app.engine.evaluator import RuleResult


class BankruptcyEvaluator:
    rule_type = "bankruptcy_check"

    def evaluate(self, app, criteria: dict, lender_context: dict) -> RuleResult | None:
        no_bankruptcy = criteria.get("no_bankruptcy", False)
        max_bk_years = criteria.get("max_bankruptcy_years")

        if not no_bankruptcy and max_bk_years is None:
            return None

        has_bk = app.has_bankruptcy
        discharge_years = app.bankruptcy_discharge_years

        if not has_bk:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Bankruptcy History",
                passed=True,
                expected_value="No recent bankruptcy" if no_bankruptcy else f"Discharged {max_bk_years}+ years ago",
                actual_value="No bankruptcy",
                message="No bankruptcy history",
                score_contribution=5.0,
            )

        # Has bankruptcy
        if no_bankruptcy and max_bk_years is None:
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Bankruptcy History",
                passed=False,
                is_hard_fail=True,
                expected_value="No bankruptcy allowed",
                actual_value="Has bankruptcy",
                message="Bankruptcy is not accepted by this lender",
                score_contribution=0.0,
            )

        if max_bk_years is not None and discharge_years is not None:
            passed = discharge_years >= max_bk_years
            return RuleResult(
                rule_type=self.rule_type,
                rule_label="Bankruptcy History",
                passed=passed,
                is_hard_fail=not passed,
                expected_value=f"Discharged {max_bk_years}+ years ago",
                actual_value=f"Discharged {discharge_years} years ago",
                message=(
                    f"Bankruptcy discharged {discharge_years} years ago meets the {max_bk_years}-year requirement"
                    if passed
                    else f"Bankruptcy discharged only {discharge_years} years ago, requires {max_bk_years}+ years"
                ),
                score_contribution=5.0 if passed else 0.0,
            )

        return RuleResult(
            rule_type=self.rule_type,
            rule_label="Bankruptcy History",
            passed=False,
            is_hard_fail=True,
            expected_value=f"Discharged {max_bk_years}+ years ago" if max_bk_years else "No bankruptcy",
            actual_value="Has bankruptcy, discharge date unknown",
            message="Bankruptcy present but discharge date not provided",
            score_contribution=0.0,
        )
