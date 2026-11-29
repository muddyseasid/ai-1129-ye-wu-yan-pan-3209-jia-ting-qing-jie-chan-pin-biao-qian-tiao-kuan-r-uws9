from dataclasses import dataclass
from datetime import date, datetime, timezone


def stamp(raw):
    value = datetime.fromisoformat(raw)
    if value.tzinfo is None:
        raise ValueError("公告发布时间缺少时区")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True)
class Notice:
    code: str
    revision: str
    publish: datetime
    begin: date
    end: date | None
    market: str
    clauses: tuple[dict, ...]

    @classmethod
    def read(cls, register):
        first = date.fromisoformat(register["effective_from"])
        last = date.fromisoformat(register["effective_until"]) if register.get("effective_until") else None
        for field in ("number", "edition", "market"):
            if not isinstance(register[field], str) or not register[field].strip():
                raise ValueError(f"公告缺少必要标识 {field}")
        if not isinstance(register["clauses"], list) or any(not isinstance(entry, dict) for entry in register["clauses"]):
            raise ValueError("公告条款应为对象清单")
        if last is not None and last <= first:
            raise ValueError("公告失效日期须晚于生效日")
        return cls(register["number"], register["edition"], stamp(register["published_at"]), first, last,
                   register["market"], tuple(register["clauses"]))

    def enters(self, test_day):
        return self.begin <= test_day and (self.end is None or test_day < self.end)
