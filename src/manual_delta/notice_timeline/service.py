from datetime import date
from .contracts import stamp
from .effective import add_origin, revision_manifest, visible_notices


def run(case, prior):
    item = prior["pack_market"]
    editions, disputed, inactive = visible_notices(case["notices"], item["market"], stamp(item["freeze"]),
                                                 date.fromisoformat(item["on_day"]))
    clauses = add_origin(editions)
    return {
        "active_clauses": clauses,
        "disputes": disputed,
        "inactive": inactive,
        "editions": revision_manifest(editions),
        "summary": {"生效公告": len(editions), "有效条款": len(clauses), "版本冲突": len(disputed)},
    }
