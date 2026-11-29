from collections import Counter
from math import log1p
from unicodedata import normalize
from .contracts import Posting, Signals


def fold(text):
    return normalize("NFKC", text).casefold()


def expand(terms, vocabulary):
    out = set(terms)
    for term in terms:
        out.update(fold(alias).strip() for alias in vocabulary.get(term, ()) if alias.strip())
    return tuple(sorted(out))


def compare(clauses, words, category):
    index = [Posting.read(row) for row in clauses]
    if not index:
        return {}
    bags = {doc.key: Counter({term: fold(doc.title).count(term) * 2 + fold(doc.body).count(term) for term in words})
            for doc in index}
    df = {term: sum(bag[term] > 0 for bag in bags.values()) for term in words}
    output = {}
    if len(bags) != len(index):
        raise ValueError("倒排索引只接收已消歧条款")
    for doc in index:
        bag = bags[doc.key]
        topical = {token for token in words if any(token in fold(tag) for tag in doc.themes)}
        product_fit = category in doc.products or "*" in doc.products
        observed = [term for term in words if bag[term]]
        text_score = sum(log1p((len(index) + 1) / (df[term] + 1)) * bag[term] / (bag[term] + 2)
                         for term in observed)
        topic_score = (2 * len(topical) + int(product_fit)) if product_fit else 0.0
        if text_score > 0 or topic_score > 0:
            output[doc.key] = Signals(text_score, float(topic_score), tuple(sorted(set(observed) | topical)))
    return output


def ranks(signals):
    ordering = {}
    for name in ("keyword", "tag"):
        ordering[name] = sorted((key for key, word in signals.items() if getattr(word, name)),
                                key=lambda key: (-getattr(signals[key], name), key))
    score = {key: 0.0 for key in signals}
    for vector in ordering.values():
        for rank, identifier in enumerate(vector, 1):
            score[identifier] += 1 / (8 + rank)
    return score



def signal_coverage(signals):
    both = sum(sig.keyword > 0 and sig.tag > 0 for sig in signals.values())
    literal_only = sum(sig.keyword > 0 and not sig.tag for sig in signals.values())
    category_only = len(signals) - both - literal_only
    return {"文本与品类均有证据": both, "仅文本证据": literal_only, "仅品类证据": category_only}



def rank_gaps(signals, order):
    return [
        {"id": identifier, "fused": round(order[identifier], 8),
         "via_text": signals[identifier].keyword > 0,
         "via_category": signals[identifier].tag > 0,
         "query_terms": list(signals[identifier].tokens)}
        for identifier in sorted(order, key=lambda key: (-order[key], key))
    ]
