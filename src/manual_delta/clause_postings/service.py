from .indexing import compare, expand, rank_gaps, ranks, signal_coverage


def run(case, prior):
    card = prior["pack_market"]
    text = prior["notice_timeline"]["active_clauses"]
    words = expand(card["query_tokens"], case.get("thesaurus", {}))
    key_scores = compare(text, words, card["category"])
    fusion = ranks(key_scores)
    candidates = [{**row, "score": round(fusion[row["id"]], 8), "matched": list(key_scores[row["id"]].tokens)}
                  for row in text if row["id"] in fusion]
    return {"clauses": sorted(candidates, key=lambda row: (-row["score"], row["id"])),
            "signal_coverage": signal_coverage(key_scores),
            "routing": rank_gaps(key_scores, fusion),
            "signal_evidence": {key: signal.explained() for key, signal in key_scores.items()},
            "expanded_terms": list(words), "unmatched": len(text) - len(candidates),
            "summary": {"有效召回": len(candidates), "合并词数": len(words), "无证据条款": len(text)-len(candidates)}}
