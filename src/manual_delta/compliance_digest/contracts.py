from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class LabelCheck:
    identifier: str
    statute: str
    revision: str
    section: str
    snippets: tuple[dict, ...]

    def validate(self, body):
        if not self.snippets:
            raise ValueError("入选条款需带原文证据")
        for quote in self.snippets:
            begin, end = quote["start"], quote["end"]
            if not 0 <= begin < end <= len(body) or body[begin:end] != quote["quote"]:
                raise ValueError(f"复核时发现原文片段不符：{self.identifier}")


def rating(value):
    points = float(value)
    if not isfinite(points) or not 0 <= points <= 3:
        raise ValueError("人工相关度限于 0–3")
    return points
