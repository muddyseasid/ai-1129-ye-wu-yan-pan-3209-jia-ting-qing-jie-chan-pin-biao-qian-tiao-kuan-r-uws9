from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from unicodedata import normalize


def observed_at(raw):
    stamp = datetime.fromisoformat(raw)
    if stamp.utcoffset() is None:
        raise ValueError("审单截止须注明时区")
    return stamp.astimezone(timezone.utc)


@dataclass(frozen=True)
class PackageCard:
    sku: str
    sales_day: date
    cutoff: datetime
    market: str
    category: str
    languages: tuple[str, ...]
    volume_ml: Decimal | None
    claims: frozenset[str]
    panels: tuple[str, ...]
    destinations: tuple[str, ...]

    @classmethod
    def from_sheet(cls, row):
        required = [row[field] for field in ("sku", "market", "category")]
        if any(not isinstance(item, str) or not item.strip() for item in required):
            raise ValueError("包装工单缺少货号、销售地或商品类别")
        value = row.get("volume")
        capacity = extract_volume(value, row.get("volume_unit", "mL"))
        sales_day = date.fromisoformat(row["sales_day"])
        cutoff = observed_at(row["decide_at"])
        panels = register_values(row, "panels", unique=True)
        languages = tuple(sorted({canonical_language(value) for value in register_values(row, "languages")}))
        return cls(required[0].strip(), sales_day, cutoff, required[1].strip(), required[2].strip(),
                   languages, capacity, frozenset(register_values(row, "claims")), panels,
                   register_values(row, "channels"))


def extract_volume(raw, unit):
    if raw is None:
        return None
    try:
        factor = {"mL": Decimal(1), "L": Decimal(1000)}[unit]
        amount = Decimal(str(raw)) * factor
    except (InvalidOperation, KeyError):
        raise ValueError("包装容积只接受 L 或 mL") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("包装容积须为有限正数")
    return amount



def register_values(row, field, unique=False):
    entries = row.get(field, [])
    if not isinstance(entries, list) or len(entries) > 32:
        raise ValueError(f"包装{field}须为最多 32 项的清单")
    if any(not isinstance(value, str) or not value.strip() for value in entries):
        raise ValueError(f"包装{field}存在空白或非文本值")
    normalized = [normalize("NFKC", value).strip() for value in entries]
    if unique and len(set(normalized)) != len(normalized):
        raise ValueError("包装面板重复登记")
    return tuple(sorted(set(normalized)))


def canonical_language(value):
    elements = value.replace('_', '-').split('-')
    head, *tail = elements
    return '-'.join([head.lower(), *(unit.upper() if len(unit) == 2 else unit.title() for unit in tail)])
