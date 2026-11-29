from collections import Counter
from dataclasses import asdict
from .applicability import eligibility
from .contracts import PackingFacts


def run(case, prior):
    facts = PackingFacts.from_ticket(prior["pack_market"])
    kept, routed = [], []
    for candidate in prior["clause_postings"]["clauses"]:
        verdict = eligibility(candidate, facts)
        value = asdict(verdict)
        value["facts"] = list(value["facts"])
        value["operator_action_required"] = verdict.requires_operator
        target = kept if verdict.decision == "active" else routed
        target.append({**candidate, "applicability": value})
    decisions = Counter(row["applicability"]["decision"] for row in routed)
    counts = Counter(row["applicability"]["code"] for row in routed)
    pending = decisions["review"]
    return {"active": kept, "routed": routed,
            "reason_counts": dict(counts), "routed_counts": dict(decisions),
            "requires_review": pending > 0,
            "summary": {"适用条款": len(kept), "例外和排除": len(routed)-pending, "包装信息待核验": pending}}
