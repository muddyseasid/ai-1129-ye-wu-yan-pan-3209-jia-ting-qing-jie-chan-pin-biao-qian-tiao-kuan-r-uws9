from manual_delta.citation_offsets.source_map import quotes, normalized, fallback
from manual_delta.citation_offsets.contracts import Citation
import pytest


# TRAP-45

def test_offsets_round_trip_original_unicode_with_expansion():
    text="🧴标记：ｅ\u0301、５００ｍＬ。"
    matches=quotes(text,["é","500ml"])
    assert [q["quote"] for q in matches]==["ｅ\u0301","５００ｍＬ"]
    assert all(text[q["start"]:q["end"]]==q["quote"] for q in matches)


def test_ligature_maps_multiple_normalized_symbols_to_one_origin():
    assert normalized("oﬃce").select(1,4)==(1,2)


def test_missing_keyword_returns_no_phantom_quote():
    assert quotes("稀释说明。",["无字样"])==[]
    assert fallback("稀释说明。另见图示。")["quote"]=="稀释说明。"


def test_corrupt_quotes_are_rejected_downstream():
    with pytest.raises(ValueError,match="原文"):
        Citation("用量","用量",0,2).verify("起始用量")


def test_equivalent_spellings_share_one_source_span_and_local_context():
    from manual_delta.citation_offsets.source_map import quotes, source_context
    body = "请见ＡＢ包装规格。"
    found = quotes(body, ["ab", "ＡＢ"])
    assert len(found) == 1
    context = source_context(body, found[0], 1)
    first, last = context["match_at"]
    assert context["text"][first:last] == "ＡＢ"
