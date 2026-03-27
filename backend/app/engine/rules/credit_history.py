from app.engine.evaluator import RuleResult


class CreditHistoryEvaluator:
    """Evaluates credit history flags: tax liens, judgements, foreclosures, repossessions, collections."""
    rule_type = "credit_history"

    CHECKS = [
        ("no_tax_liens", "has_tax_liens", "Tax Liens"),
        ("no_judgements", "has_judgements", "Judgements"),
        ("no_foreclosures", "has_foreclosures", "Foreclosures"),
        ("no_repossessions", "has_repossessions", "Repossessions"),
        ("no_collections_recent", "has_collections_recent", "Recent Collections/Charge-offs"),
    ]

    def evaluate(self, app, criteria: dict, lender_context: dict) -> list[RuleResult]:
        results = []
        for criteria_key, app_key, label in self.CHECKS:
            required_clean = criteria.get(criteria_key, False)
            if not required_clean:
                continue

            has_issue = getattr(app, app_key, False)
            passed = not has_issue

            results.append(RuleResult(
                rule_type=f"credit_history_{criteria_key}",
                rule_label=f"No {label}",
                passed=passed,
                is_hard_fail=not passed,
                expected_value=f"No {label.lower()}",
                actual_value="None" if passed else f"Has {label.lower()}",
                message=(
                    f"No {label.lower()} found"
                    if passed
                    else f"Applicant has {label.lower()}, which is not accepted"
                ),
                score_contribution=2.0 if passed else 0.0,
            ))

        return results
