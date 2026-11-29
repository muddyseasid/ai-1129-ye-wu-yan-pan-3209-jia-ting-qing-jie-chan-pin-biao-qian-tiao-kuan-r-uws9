from .source_map import fallback, proof_status, quotes, source_context


def run(case, prior):
    landed = prior["label_exemptions"]["active"]
    rows = []
    inferred = 0
    exact = set()
    for clause in landed:
        citations = quotes(clause["text"], clause["matched"])
        if not citations:
            citations = [fallback(clause["text"])]
            inferred += 1
        else:
            exact.update(hit["keyword"] for hit in citations if hit["keyword"])
        rows.append({"id": clause["id"], "text": clause["text"],
                     "citations": citations, "contexts": [source_context(clause["text"], item) for item in citations],
                     "proof_status": proof_status(citations, clause["matched"]),
                     "offset_unit": "unicode_codepoint"})
    return {"rows": rows, "fallback_count": inferred, "verified_keywords": sorted(exact),
            "summary": {"核对条款": len(rows), "原文片段数": sum(len(row["citations"]) for row in rows),
                        "带有首句回退": inferred}}
