from .review import coverage_results, intake_actions, omitted_sections, pending_actions, results, review_status


def run(case, prior):
    notice = prior["notice_timeline"]
    filters = prior["label_exemptions"]
    evidence = prior["citation_offsets"]
    selected = results(filters["active"], evidence["rows"], case.get("limit", 8))
    rejections = [{"id": c["id"], "title": c["title"], **c["applicability"]} for c in filters["routed"]]
    omitted = omitted_sections(filters["active"], selected)
    flags = prior.get("pack_market", {}).get("intake_flags", [])
    return {"results": selected, "rejected": [*notice["disputes"], *rejections],
            "quality": coverage_results(selected, case.get("review_grades", {})),
            "readiness": review_status(notice["disputes"], rejections, selected),
            "work_order": prior.get("pack_market", {}).get("sku"),
            "operator_checklist": pending_actions(selected, rejections) + intake_actions(flags),
            "omitted_sections": omitted,
            "quoted_terms": evidence.get("verified_keywords", []),
            "summary": {"标签核验清单": len(selected), "排除或需复核": len(notice["disputes"])+len(rejections)}}
