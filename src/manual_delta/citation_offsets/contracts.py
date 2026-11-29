from dataclasses import dataclass


@dataclass(frozen=True)
class Citation:
    keyword: str
    quote: str
    start: int
    end: int

    def verify(self, body):
        if not (0 <= self.start < self.end <= len(body)) or body[self.start:self.end] != self.quote:
            raise ValueError("引用偏移与原文不一致")


@dataclass(frozen=True)
class Folded:
    plain: str
    spans: tuple[tuple[int, int], ...]

    def select(self, first, last):
        if not 0 <= first < last <= len(self.spans):
            raise ValueError("不存在该归一化区间")
        return self.spans[first][0], self.spans[last-1][1]
