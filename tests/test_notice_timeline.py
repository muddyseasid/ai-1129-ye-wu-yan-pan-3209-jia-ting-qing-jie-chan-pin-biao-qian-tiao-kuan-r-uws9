from datetime import date
from manual_delta.notice_timeline.contracts import stamp
from manual_delta.notice_timeline.effective import visible_notices, add_origin


AS_OF=stamp("2026-11-29T13:00+08:00")
DAY=date(2026,12,1)


def rule(code="H8", edition="v1", reported="2026-11-28T10:00+08:00", end=None):
    return {"number":code, "edition":edition, "published_at":reported, "effective_from":"2026-11-20",
            "effective_until":end,"market":"译港","clauses":[{"section":"2.3", "text":"标签文字"}]}


# TRAP-42

def test_later_notice_does_not_change_historical_applicability():
    latest=rule(edition="v2",reported="2026-11-29T13:05+08:00")
    kept, conflict, rejected=visible_notices([rule(),latest],"译港",AS_OF,DAY)
    assert [row.revision for row in kept] == ["v1"] and conflict==[] and rejected=={"UNPUBLISHED":1}


# TRAP-25

def test_overlapping_revisions_are_withheld_as_a_pair():
    active, disputed, _=visible_notices([rule(),rule(edition="v2")],"译港",AS_OF,DAY)
    assert not active and disputed[0]["versions"]==["v1","v2"]


def test_end_date_is_exclusive():
    active, _, ignored=visible_notices([rule(end="2026-12-01")],"译港",AS_OF,DAY)
    assert active==[] and ignored["OUTSIDE_EFFECTIVE_DATES"]==1


def test_add_origin_produces_compound_citation_key():
    active, _, _=visible_notices([rule()],"译港",AS_OF,DAY)
    assert add_origin(active)[0]["id"]=="H8/v1/2.3"


def test_same_signed_policy_is_one_version_even_if_json_key_order_changes():
    source = rule()
    second = source | {"clauses": [{"text": "标签文字", "section": "2.3"}]}
    kept, disputed, _ = visible_notices([source, second], "译港", AS_OF, DAY)
    assert len(kept) == 1 and disputed == []



def test_republished_identical_version_keeps_earliest_signed_timestamp():
    first = rule()
    repeat = rule(reported="2026-11-29T10:00+08:00")
    for order in ([first, repeat], [repeat, first]):
        versions, conflicts, _ = visible_notices(order, "译港", AS_OF, DAY)
        assert conflicts == [] and versions[0].publish == stamp(first["published_at"])
