from manual_delta.compliance_digest.review import coverage_results, results
import pytest


def test_unlabeled_is_distinct_from_missing_every_positive():
    no_labels=coverage_results([], {})
    missing_all=coverage_results([], {"D":3})
    assert no_labels["recall"] is None and missing_all["recall"]==0


def test_judged_partial_recall_topk_preserves_grades():
    summary=coverage_results([{"id":"A"}], {"A":1,"B":3})
    assert summary["recall"]==0.5 and 0<summary["ndcg"]<1


def test_citations_are_validated_before_sheet_is_reported():
    row={"id":"A","notice":"E","edition":"2","section":"5","title":"用量","score":1,"effective_from":"2026-06-01"}
    proof={"id":"A","text":"用量查看说明","citations":[{"start":0,"end":2,"quote":"用量"}]}
    final=results([row],[proof],1)
    assert final[0]["citations"]==proof["citations"]


def test_excessive_handover_limit_is_rejected():
    with pytest.raises(ValueError,match="最多"):
        results([], [], 21)


def test_duplicate_clause_cannot_inflate_normalized_gain():
    picked = [{"id": "A"}, {"id": "A"}]
    assert coverage_results(picked, {"A": 3})["ndcg"] == 1.0


def test_unresolved_facts_generate_an_operator_task():
    from manual_delta.compliance_digest.review import pending_actions, review_status
    blocked = [{"id":"T/5", "decision":"review", "code":"MISSING_VOLUME"}]
    assert review_status([], blocked, []) == "REVIEW_REQUIRED"
    assert pending_actions([], blocked) == [{"id":"T/5", "action":"CONFIRM_PACKAGING_FACTS", "reason":"MISSING_VOLUME"}]
