"""
Core matching engine.
Evaluates a single application against a single lender (all programs and tiers).
"""

from app.engine.evaluator import RuleResult
from app.engine.registry import GLOBAL_EVALUATORS, TIER_EVALUATORS, CREDIT_HISTORY_EVALUATOR
from app.engine.scorer import calculate_fit_score


def _check_program_eligibility(app, program) -> tuple[bool, str | None]:
    """Check if application meets program-level eligibility gates."""
    gates = program.eligibility_criteria or {}

    # Personal guarantee requirement
    requires_pg = gates.get("requires_personal_guarantee")
    if requires_pg is True and not app.has_personal_guarantee:
        return False, "Program requires personal guarantee"
    if requires_pg is False and app.has_personal_guarantee:
        # Corp-only programs: skip if applicant has PG (they should match PG programs instead)
        pass  # Don't disqualify, just lower priority

    # PayNet requirement (Stearns-specific)
    requires_paynet = gates.get("requires_paynet")
    if requires_paynet is True and app.paynet_score is None:
        return False, "Program requires PayNet score"
    if requires_paynet is False and app.paynet_score is not None:
        return False, "Program is for applicants without PayNet score"

    # Medical license requirement
    if gates.get("requires_medical_license") and not app.has_medical_license:
        return False, "Program requires medical license"

    # Trucking requirement
    if gates.get("requires_trucking_industry"):
        category = (app.business_industry_category or "").lower()
        industry = (app.business_industry or "").lower()
        if "trucking" not in category and "trucking" not in industry:
            return False, "Program is for trucking industry only"

    # Startup eligibility
    is_startup = app.is_startup or (
        app.years_in_business is not None and float(app.years_in_business) < 2
    )
    if gates.get("is_startup_eligible") is False and is_startup:
        return False, "Program does not accept startups"

    # Eligible industries (Apex A+ specific)
    eligible_industries = gates.get("eligible_industries")
    if eligible_industries:
        category = (app.business_industry_category or "").lower()
        if not any(ind.lower() in category or category in ind.lower() for ind in eligible_industries):
            return False, f"Industry not in eligible list for this program"

    # Homeownership (Citizens-specific program gate)
    if gates.get("requires_homeownership") and not app.is_homeowner:
        return False, "Program requires homeownership"

    return True, None


def _evaluate_tier(app, tier, lender_context: dict) -> tuple[list[RuleResult], bool]:
    """Evaluate all rules for a specific tier. Returns (results, all_passed)."""
    criteria = tier.criteria or {}
    all_results = []

    # Standard evaluators
    for evaluator in TIER_EVALUATORS:
        result = evaluator.evaluate(app, criteria, lender_context)
        if result is not None:
            all_results.append(result)

    # Credit history evaluator (returns list)
    credit_results = CREDIT_HISTORY_EVALUATOR.evaluate(app, criteria, lender_context)
    all_results.extend(credit_results)

    all_passed = all(r.passed for r in all_results)
    return all_results, all_passed


async def evaluate_lender(app, lender) -> dict:
    """
    Evaluate a loan application against a single lender.
    Returns dict with: is_eligible, best_program_name, best_tier_name, fit_score, summary, details.
    """
    lender_context = {
        "excluded_states": lender.excluded_states or [],
        "excluded_industries": lender.excluded_industries or [],
        "excluded_equipment": lender.excluded_equipment or [],
        "requires_us_citizen": lender.requires_us_citizen,
    }

    # Step 1: Global restrictions
    global_results = []
    for evaluator in GLOBAL_EVALUATORS:
        result = evaluator.evaluate(app, {}, lender_context)
        if result is not None:
            global_results.append(result)

    # If any hard fail in global restrictions, reject immediately
    hard_fails = [r for r in global_results if not r.passed and r.is_hard_fail]
    if hard_fails:
        return {
            "is_eligible": False,
            "best_program_name": None,
            "best_tier_name": None,
            "fit_score": 0,
            "summary": hard_fails[0].message,
            "details": [r.to_dict() for r in global_results],
        }

    # Step 2: Evaluate programs (sorted by priority, highest first)
    active_programs = [p for p in lender.programs if p.is_active]
    active_programs.sort(key=lambda p: p.priority, reverse=True)

    best_match = None
    closest_miss = None
    closest_miss_pass_count = -1

    for program in active_programs:
        # Check program eligibility gates
        eligible, reason = _check_program_eligibility(app, program)
        if not eligible:
            continue

        # Evaluate tiers (sorted by rank, best first)
        active_tiers = [t for t in program.tiers if t.is_active]
        active_tiers.sort(key=lambda t: t.rank)

        for tier in active_tiers:
            tier_results, all_passed = _evaluate_tier(app, tier, lender_context)

            if all_passed:
                all_details = global_results + tier_results
                score = calculate_fit_score(all_details, tier.rank, True)
                best_match = {
                    "is_eligible": True,
                    "best_program_name": program.name,
                    "best_tier_name": tier.name,
                    "fit_score": score,
                    "summary": f"Eligible for {program.name} - {tier.name}",
                    "details": [r.to_dict() for r in all_details],
                }
                break  # Matched this tier, done with this program

            # Track closest miss
            pass_count = sum(1 for r in tier_results if r.passed)
            if pass_count > closest_miss_pass_count:
                closest_miss_pass_count = pass_count
                closest_miss = {
                    "program_name": program.name,
                    "tier_name": tier.name,
                    "results": global_results + tier_results,
                }

        if best_match:
            break  # Found a match, stop looking at other programs

    if best_match:
        return best_match

    # No match found — return closest miss details
    if closest_miss:
        all_details = closest_miss["results"]
        failed = [r for r in all_details if not r.passed]
        summary = f"Not eligible. Closest: {closest_miss['program_name']} - {closest_miss['tier_name']}. "
        if failed:
            summary += f"Failed: {', '.join(r.rule_label for r in failed[:3])}"

        return {
            "is_eligible": False,
            "best_program_name": closest_miss["program_name"],
            "best_tier_name": closest_miss["tier_name"],
            "fit_score": 0,
            "summary": summary,
            "details": [r.to_dict() for r in all_details],
        }

    return {
        "is_eligible": False,
        "best_program_name": None,
        "best_tier_name": None,
        "fit_score": 0,
        "summary": "No matching programs found",
        "details": [r.to_dict() for r in global_results],
    }
