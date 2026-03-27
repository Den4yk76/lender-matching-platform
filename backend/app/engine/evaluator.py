"""
Base types for the rule evaluation engine.
Each evaluator implements evaluate() and returns a RuleResult.
"""

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class RuleResult:
    rule_type: str
    rule_label: str
    passed: bool
    is_hard_fail: bool = False
    expected_value: str | None = None
    actual_value: str | None = None
    message: str = ""
    score_contribution: float = 0.0
    details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "rule_type": self.rule_type,
            "rule_label": self.rule_label,
            "passed": self.passed,
            "is_hard_fail": self.is_hard_fail,
            "expected_value": self.expected_value,
            "actual_value": self.actual_value,
            "message": self.message,
            "score_contribution": self.score_contribution,
        }


class RuleEvaluator(Protocol):
    rule_type: str

    def evaluate(
        self,
        app: Any,
        criteria: dict,
        lender_context: dict,
    ) -> RuleResult | None:
        """Evaluate a rule. Return None if not applicable."""
        ...
