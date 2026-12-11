from dataclasses import dataclass
from typing import Protocol


class PricingStrategy(Protocol):
    def calculate(self, hours: int, promo_code: str | None) -> float: ...


@dataclass(frozen=True)
class HourlyRateStrategy:
    hourly_rate: float
    bulk_threshold_hours: int | None = None
    bulk_discount: float = 0.0
    fixed_fee: float = 0.0
    allowed_promo: str | None = None
    promo_discount: float = 0.0

    def calculate(self, hours: int, promo_code: str | None) -> float:
        total = hours * self.hourly_rate + self.fixed_fee
        if self.bulk_threshold_hours is not None and hours >= self.bulk_threshold_hours:
            total *= 1.0 - self.bulk_discount
        if self.allowed_promo and promo_code == self.allowed_promo:
            total *= 1.0 - self.promo_discount
        return round(total, 2)


PRICING_STRATEGIES: dict[str, PricingStrategy] = {
    "desk": HourlyRateStrategy(hourly_rate=500.0),
    "room": HourlyRateStrategy(hourly_rate=1500.0, bulk_threshold_hours=4, bulk_discount=0.10),
    "hall": HourlyRateStrategy(
        hourly_rate=4000.0, allowed_promo="TEAM15", promo_discount=0.15
    ),
    "vip": HourlyRateStrategy(hourly_rate=6000.0, fixed_fee=1000.0),
    "event": HourlyRateStrategy(
        hourly_rate=10000.0, bulk_threshold_hours=7, bulk_discount=0.20
    ),
}

GLOBAL_PROMOS: dict[str, float] = {
    "STUDENT10": 0.10,
}


def calculate_price(resource: str, hours: int, promo_code: str | None) -> float:
    strategy = PRICING_STRATEGIES.get(resource)
    if strategy is None:
        raise ValueError(f"Unknown resource: {resource}")

    price = strategy.calculate(hours=hours, promo_code=promo_code)
    if promo_code and promo_code in GLOBAL_PROMOS:
        price = round(price * (1.0 - GLOBAL_PROMOS[promo_code]), 2)
    return price