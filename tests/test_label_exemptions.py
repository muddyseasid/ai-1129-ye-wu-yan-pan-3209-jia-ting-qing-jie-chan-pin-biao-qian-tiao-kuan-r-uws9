from decimal import Decimal
from manual_delta.label_exemptions.contracts import PackingFacts
from manual_delta.label_exemptions.applicability import eligibility


CLAUSE={"languages":["zh-CN"],"products":["地面"],"exception_rules":[{"id":"E8","less_than_ml":250,"level":1,"channels":["试用"]}]}


def facts(capacity, channels=("试用",), language="zh-CN"):
    return PackingFacts((language,), ("背面",), frozenset(), "地面", capacity, frozenset(channels))


def test_exact_volume_boundary_keeps_obligation():
    assert eligibility(CLAUSE,facts(Decimal("250"))).decision == "active"
    assert eligibility(CLAUSE,facts(Decimal("249.999"))).code == "E8"


def test_missing_volume_routes_review():
    assert eligibility(CLAUSE,facts(None)).code == "MISSING_VOLUME"


def test_other_sale_channel_cannot_use_trial_exemption():
    assert eligibility(CLAUSE,facts(Decimal(100),("零售",))).decision == "active"


def test_unrelated_language_is_removed_before_exemption_evaluation():
    assert eligibility(CLAUSE,facts(None,language="en")).code == "LANGUAGE_UNRELATED"


def test_first_applicable_rule_keeps_earlier_unresolved_requirement():
    stronger = {"id": "P1", "less_than_ml": 125, "level": 0}
    general = {"id": "P2", "level": 2}
    clause = CLAUSE | {"exception_rules": [general, stronger]}
    assert eligibility(clause, facts(None)).code == "MISSING_VOLUME"
    assert eligibility(clause, facts(Decimal(150))).code == "P2"


def test_panel_qualification_rejects_unspecified_layout():
    rule = {"id": "P3", "only_panels": ["背面"], "level": 0}
    card = PackingFacts(("zh-CN",), (), frozenset(), "地面", Decimal(100), frozenset())
    assert eligibility(CLAUSE | {"exception_rules": [rule]}, card).code == "MISSING_PANEL_LAYOUT"
