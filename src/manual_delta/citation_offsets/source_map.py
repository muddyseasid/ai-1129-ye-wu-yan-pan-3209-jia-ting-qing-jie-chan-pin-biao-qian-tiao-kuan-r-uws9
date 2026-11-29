from dataclasses import asdict
import unicodedata
from .contracts import Citation, Folded


def normalized(text):
    regions = []
    start = 0
    for index, char in enumerate(text):
        if index and not unicodedata.combining(char):
            regions.append((start, index))
            start = index
    if text:
        regions.append((start, len(text)))
    parts = []
    markers = []
    for left, right in regions:
        token = unicodedata.normalize("NFKC", text[left:right]).casefold()
        parts.append(token)
        markers.extend([(left, right)] * len(token))
    return Folded("".join(parts), tuple(markers))


def quotes(text, keywords):
    visible = normalized(text)
    candidates = {}
    for needle in keywords:
        sought = normalized(needle).plain.strip()
        if not sought:
            continue
        index = visible.plain.find(sought)
        if index < 0:
            continue
        lo, hi = visible.select(index, index+len(sought))
        quote = Citation(needle, text[lo:hi], lo, hi)
        quote.verify(text)
        candidates.setdefault((lo, hi), quote)
    return [asdict(row) for row in sorted(candidates.values(), key=lambda item:(item.start,-item.end,item.keyword))]


def fallback(text):
    first = min((text.index(mark)+1 for mark in ("。", ". ", "\n") if mark in text), default=len(text))
    return {"keyword": None, "quote": text[:first], "start": 0, "end": first}



def source_context(text, citation, window=24):
    fragment = Citation(citation.get("keyword"), citation["quote"], citation["start"], citation["end"])
    fragment.verify(text)
    left = max(0, fragment.start - window)
    right = min(len(text), fragment.end + window)
    return {"text": text[left:right], "starts_at": left, "ends_at": right,
            "match_at": [fragment.start-left, fragment.end-left]}



def proof_status(citations, raw_terms):
    referenced = {item["keyword"] for item in citations if item["keyword"]}
    known = set(raw_terms)
    return {
        "source_available": bool(citations),
        "direct_query_match": bool(referenced),
        "matched_terms": sorted(referenced),
        "unquoted_terms": sorted(known - referenced),
    }
