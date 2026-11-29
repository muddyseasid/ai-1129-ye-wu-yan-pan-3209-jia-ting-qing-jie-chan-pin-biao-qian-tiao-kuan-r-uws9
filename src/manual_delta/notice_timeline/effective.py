from collections import defaultdict, Counter
from json import dumps
from .contracts import Notice


def visible_notices(register, market, cutoff, sales_day):
    in_scope = defaultdict(dict)
    removed = Counter()
    for row in register:
        try:
            notice = Notice.read(row)
        except (TypeError, KeyError, ValueError):
            removed["INVALID_NOTICE"] += 1
            continue
        if notice.market not in (market, "*"):
            removed["OTHER_MARKET"] += 1
        elif notice.publish > cutoff:
            removed["UNPUBLISHED"] += 1
        elif not notice.enters(sales_day):
            removed["OUTSIDE_EFFECTIVE_DATES"] += 1
        else:
            key = notice.code
            signature = (notice.revision, policy_signature(notice))
            previous = in_scope[key].get(signature)
            if previous is None or notice.publish < previous.publish:
                in_scope[key][signature] = notice
    editions, disputes = [], []
    for key, timeline in sorted(in_scope.items()):
        items = list(timeline.values())
        if len(items) != 1:
            disputes.append({"id": key, "reason": "OVERLAPPING_NOTICE", "versions": sorted({o.revision for o in items})})
        else:
            editions.append(items[0])
    return editions, disputes, dict(removed)


def add_origin(notices):
    rows = []
    for notice in notices:
        identifiers = [entry["section"] for entry in notice.clauses]
        if len(set(identifiers)) != len(identifiers):
            raise ValueError(f"同版公告报送了重复条款：{notice.code}/{notice.revision}")
        for entry in notice.clauses:
            rows.append({**entry, "id": f"{notice.code}/{notice.revision}/{entry['section']}",
                         "notice": notice.code, "edition": notice.revision,
                         "effective_from": notice.begin.isoformat(), "published_at": notice.publish.isoformat()})
    return sorted(rows, key=lambda row: row["id"])



def policy_signature(notice):
    sections = sorted(dumps(row, ensure_ascii=False, sort_keys=True) for row in notice.clauses)
    return (
        notice.code,
        notice.market,
        notice.begin,
        notice.end,
        tuple(sections),
    )


def revision_manifest(notices):
    return [{"notice": row.code, "version": row.revision,
             "from": row.begin.isoformat(), "through_exclusive": row.end.isoformat() if row.end else None,
             "market": row.market, "sections": len(row.clauses), "published_at": row.publish.isoformat()}
            for row in notices]
