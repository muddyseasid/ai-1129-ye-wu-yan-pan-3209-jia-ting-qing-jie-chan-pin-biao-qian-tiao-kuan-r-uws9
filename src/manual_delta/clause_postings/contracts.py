from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Signals:
    keyword: float
    tag: float
    tokens: tuple[str, ...]

    def explained(self):
        return {"文本信号": round(self.keyword, 8), "品类信号": round(self.tag, 8), "命中词": list(self.tokens)}

    def __post_init__(self):
        if not all(isfinite(value) and value >= 0 for value in (self.keyword, self.tag)):
            raise ValueError("召回分数必须为有限非负数")


@dataclass(frozen=True)
class Posting:
    key: str
    body: str
    title: str
    themes: tuple[str, ...]
    products: tuple[str, ...]

    @classmethod
    def read(cls, raw):
        heading, text = raw["title"], raw["text"]
        if not heading.strip() or not text.strip():
            raise ValueError("标题与条款原文为必填")
        return cls(raw["id"], text, heading, tuple(raw["themes"]), tuple(raw["products"]))
