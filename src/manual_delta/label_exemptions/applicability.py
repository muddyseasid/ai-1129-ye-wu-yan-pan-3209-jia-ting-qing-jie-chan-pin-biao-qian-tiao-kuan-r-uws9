from decimal import Decimal, InvalidOperation
from .contracts import ExceptionResult, MISSING


def exception(rule, facts):
    required = frozenset(rule.get("all_claims", ()))
    if required - facts.claim_words:
        return None
    if rule.get("channels") and not facts.channels.intersection(rule["channels"]):
        return None
    if "only_panels" in rule and facts.views and not set(facts.views) <= set(rule["only_panels"]):
        return None
    if "less_than_ml" in rule:
        try:
            limit = Decimal(str(rule["less_than_ml"]))
        except InvalidOperation:
            return ExceptionResult("review", "INVALID_EXCEPTION_LIMIT")
        if not limit.is_finite() or limit <= 0:
            return ExceptionResult("review", "INVALID_EXCEPTION_LIMIT")
        if facts.volume is None:
            return MISSING
        if facts.volume >= limit:
            return None
    if "only_panels" in rule and not facts.views:
        return ExceptionResult("review", "MISSING_PANEL_LAYOUT")
    rationale = list(sorted(required))
    if "less_than_ml" in rule:
        rationale.append(f"容积 < {rule['less_than_ml']} mL")
    if rule.get("channels"):
        rationale += sorted(facts.channels.intersection(rule["channels"]))
    return ExceptionResult("exempt", rule["id"], tuple(rationale))


def eligibility(clause, details):
    if "*" not in clause["products"] and details.category not in clause["products"]:
        return ExceptionResult("out", "OTHER_CATEGORY")
    if clause.get("required_claim") and clause["required_claim"] not in details.claim_words:
        return ExceptionResult("out", "CLAIM_NOT_PRESENT")
    available = set(clause["languages"])
    relevant = available.intersection(details.language)
    if not relevant:
        return ExceptionResult("out", "LANGUAGE_UNRELATED")
    possible = [hit for row in sorted(clause.get("exception_rules", []), key=lambda row: (row["level"], row["id"]))
                if (hit := exception(row, details)) is not None]
    if possible:
        return possible[0]
    return ExceptionResult("active", "REQUIRES_CHECK", tuple(sorted(relevant)))
