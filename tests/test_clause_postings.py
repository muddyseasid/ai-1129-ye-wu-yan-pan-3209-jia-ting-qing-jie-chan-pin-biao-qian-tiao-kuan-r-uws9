from manual_delta.clause_postings.contracts import Signals
from manual_delta.clause_postings.indexing import compare, expand, ranks


def doc(code, title, body, tags, products=("地面",)):
    return {"id":code,"title":title,"text":body,"themes":tags,"products":products}


# TRAP-50

def test_rank_fusion_is_unchanged_when_signal_units_scale():
    first={"D1":Signals(100,1,()),"D2":Signals(10,20,()),"D3":Signals(0,5,())}
    later={key:Signals(row.keyword/50,row.tag,row.tokens) for key,row in first.items()}
    assert ranks(first)==ranks(later)


def test_thesaurus_only_expands_requested_terms():
    assert expand(["用量"],{"用量":["冲洗","用量"],"手套":["防护"]}) == ("冲洗","用量")


def test_candidate_has_lexical_and_topic_evidence():
    evidence=compare([doc("R1","清洁剂用量","宜标注用量",["用量信息"])], ["用量"],"地面")
    assert evidence["R1"].keyword>0 and evidence["R1"].tag==3


def test_empty_visible_notices_produce_no_candidates():
    assert compare([], ["标签"], "地面") == {}


def test_text_only_candidate_is_distinguished_from_product_only_candidate():
    from manual_delta.clause_postings.indexing import compare, signal_coverage
    entries = [{"id":"A", "title":"容量说明", "text":"净含量", "themes":[], "products":["其他"]},
               {"id":"B", "title":"面板", "text":"宽度", "themes":[], "products":["地板清洁剂"]}]
    measures = compare(entries, ("容量",), "地板清洁剂")
    assert signal_coverage(measures) == {"文本与品类均有证据":0, "仅文本证据":1, "仅品类证据":1}
