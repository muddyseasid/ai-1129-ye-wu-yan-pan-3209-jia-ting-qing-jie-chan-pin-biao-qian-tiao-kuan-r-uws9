import re
import unicodedata
from .contracts import PackageCard


LANGUAGE = re.compile(r"[a-z]{2,3}(?:-[A-Za-z]{2,4})*")


def lexemes(raw):
    normalized = unicodedata.normalize("NFKC", raw).casefold()
    groups = re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+", normalized)
    terms = list(dict.fromkeys(groups))
    if len(terms) > 32:
        raise ValueError("检索词最多 32 个")
    return terms


def parse(ticket, query):
    card = PackageCard.from_sheet(ticket)
    if not card.languages or any(not LANGUAGE.fullmatch(language) for language in card.languages):
        raise ValueError("每个包装语言应为 zh-CN、en 等有效标记")
    return card, lexemes(query)


def packaging_review(card):
    flags = []
    if not card.panels:
        flags.append({"code":"PANEL_LAYOUT_UNREPORTED", "field":"panels"})
    if card.volume_ml is None:
        flags.append({"code":"PACK_VOLUME_UNREPORTED", "field":"volume"})
    if not card.destinations:
        flags.append({"code":"SALES_CHANNEL_UNREPORTED", "field":"channels"})
    return flags
