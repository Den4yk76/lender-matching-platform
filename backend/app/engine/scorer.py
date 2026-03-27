"""
Fit score calculator.
Produces a score from 0-100 based on how well an application matches a lender tier.
"""

from app.engine.evaluator import RuleResult


def calculate_fit_score(
    details: list[RuleResult],
    tier_rank: int | None,
    is_eligible: bool,
) -> int:
    """
    Calculate fit score 0-100.

    Scoring dimensions:
    - Tier quality bonus: 30 pts (rank 1=30, rank 2=20, rank 3=10, rank 4+=5)
    - Rule evaluator contributions: up to ~70 pts total

    If ineligible, score = 0.
    """
    if not is_eligible:
        return 0

    # Tier quality bonus
    tier_bonus = {1: 30, 2: 20, 3: 10, 4: 5, 5: 3}.get(tier_rank or 99, 2)

    # Sum rule contributions
    rule_score = sum(d.score_contribution for d in details)

    # Cap rule score at 70 to leave room for tier bonus
    rule_score = min(70.0, rule_score)

    total = tier_bonus + rule_score
    return min(100, max(0, int(total)))
