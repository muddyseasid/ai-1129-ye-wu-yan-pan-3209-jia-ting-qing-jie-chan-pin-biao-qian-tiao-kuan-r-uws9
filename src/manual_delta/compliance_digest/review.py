from math import fsum, log2
from .contracts import LabelCheck, rating


def coverage_results(candidates, judgments):
    grades = {value: rating(label) for value, label in judgments.items()}
    relevant = {value for value, rank in grades.items() if rank > 0}
    if not relevant:
        return {"status": "UNLABELED", "recall": None, "ndcg": None, "positive": 0}
    identifiers = list(dict.fromkeys(row["id"] for row in candidates))
    count = len(identifiers)
    ideal = fsum((2 **value -1)/log2(i+2) for i,value in enumerate(sorted(grades.values(), reverse=True)[:count]))
    actual = fsum((2 **grades.get(key,0) -1)/log2(i+2) for i,key in enumerate(identifiers))
    return {"status": "MEASURED", "recall": len(set(identifiers) & relevant) / len(relevant),
            "ndcg": round(actual/ideal, 8) if ideal else 0.0, "positive": len(relevant)}


def results(offers, fragments, max_sections):
    if type(max_sections) is not int or not 1 <= max_sections <= 20:
        raise ValueError("交接最多允许 1 至 20 条")
    grouped = {row["id"]: row for row in fragments}
    picked = []
    for clause in offers[:max_sections]:
        passages = grouped[clause["id"]]
        proof = LabelCheck(clause["id"], clause["notice"], clause["edition"], clause["section"],
                           tuple(passages["citations"]))
        proof.validate(passages["text"])
        picked.append({"id": proof.identifier, "title": clause["title"], "score": clause["score"],
                       "notice": proof.statute, "edition": proof.revision, "section": proof.section,
                       "citations": list(proof.snippets), "effective_from": clause["effective_from"],
                       "reasons": ["查询证据与销售地区匹配", "核对包装实际印刷内容"]})
    return picked



def pending_actions(selected, uncertain):
    decisions = []
    for clause in selected:
        decisions.append({"id": clause["id"], "action": "CHECK_PACKAGE_ARTWORK",
                          "clause": f'{clause["notice"]} {clause["edition"]} · {clause["section"]}'})
    for item in uncertain:
        if item["decision"] == "review":
            decisions.append({"id": item["id"], "action": "CONFIRM_PACKAGING_FACTS", "reason": item["code"]})
    return decisions


def review_status(notice_conflicts, routed, selected):
    if notice_conflicts or any(row["decision"] == "review" for row in routed):
        return "REVIEW_REQUIRED"
    if selected:
        return "CHECKLIST_READY"
    return "NO_IN_SCOPE_EVIDENCE"



def intake_actions(flags):
    return [{"action": "COMPLETE_INTAKE_FIELD", "field": flag["field"], "reason": flag["code"]}
            for flag in flags]


def omitted_sections(candidates, chosen):
    kept = {row["id"] for row in chosen}
    return [{"id": row["id"], "section": row["section"], "notice": row["notice"],
             "reason": "OUTPUT_LIMIT"} for row in candidates if row["id"] not in kept]
