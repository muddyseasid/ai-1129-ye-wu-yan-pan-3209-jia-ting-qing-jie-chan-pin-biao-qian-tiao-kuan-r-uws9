from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ExceptionResult:
    decision: str
    code: str
    facts: tuple[str, ...] = ()

    @property
    def requires_operator(self):
        return self.decision in {"active", "review"}


@dataclass(frozen=True)
class PackingFacts:
    language: tuple[str, ...]
    views: tuple[str, ...]
    claim_words: frozenset[str]
    category: str
    volume: Decimal | None
    channels: frozenset[str]

    @classmethod
    def from_ticket(cls, ticket):
        litres = ticket["volume_ml"]
        return cls(tuple(ticket["languages"]), tuple(ticket["panels"]), frozenset(ticket["claims"]),
                   ticket["category"], Decimal(litres) if litres is not None else None, frozenset(ticket["channels"]))


MISSING = ExceptionResult("review", "MISSING_VOLUME")
