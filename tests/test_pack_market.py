from decimal import Decimal
import pytest
from manual_delta.pack_market.contracts import extract_volume
from manual_delta.pack_market.parser import lexemes, parse


def sheet():
    return {"sku":"W20","market":"译港","category":"地板清洁剂","sales_day":"2026-11-29","decide_at":"2026-11-29T10:00+08:00","languages":["zh-CN"],"panels":["正面"]}


def test_decimal_litre_conversion_preserves_boundary():
    assert extract_volume("0.250", "L") == Decimal("250.000")


def test_missing_container_volume_cannot_infer_zero():
    result, _ = parse(sheet(), "用量")
    assert result.volume_ml is None


def test_reject_duplicate_panels():
    card = {**sheet(), "panels":["背面","背面"]}
    with pytest.raises(ValueError, match="重复"):
        parse(card, "背面")


def test_fullwidth_label_query_is_canonicalized():
    assert lexemes("ｍＬ 清洁剂 ml") == ["ml", "清洁剂"]


def test_language_variants_are_normalized_to_the_card_contract():
    record, _ = parse(sheet() | {"languages": ["ZH-cn", "zh_CN"]}, "用量")
    assert record.languages == ("zh-CN",)


def test_normalized_panel_collision_is_ambiguous():
    with pytest.raises(ValueError, match="重复"):
        parse(sheet() | {"panels": ["A面", "Ａ面"]}, "容量")
