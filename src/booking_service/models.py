from dataclasses import dataclass
from enum import Enum


class BookingStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class BookingError(Exception):
    """Базовое исключение домена бронирования."""


class ValidationError(BookingError):
    """Некорректные входные данные."""


class SlotConflictError(BookingError):
    """Пересечение с существующей подтверждённой бронью."""


class BookingNotFoundError(BookingError):
    """Бронь с указанным идентификатором не найдена."""


@dataclass(frozen=True)
class BookingRequest:
    user: str
    resource: str
    start_hour: int
    end_hour: int
    promo_code: str | None = None

    @property
    def duration_hours(self) -> int:
        return self.end_hour - self.start_hour


@dataclass
class Booking:
    id: int
    user: str
    resource: str
    start_hour: int
    end_hour: int
    price: float
    status: BookingStatus = BookingStatus.CONFIRMED

    def overlaps(self, resource: str, start_hour: int, end_hour: int) -> bool:
        if self.status != BookingStatus.CONFIRMED or self.resource != resource:
            return False
        return not (end_hour <= self.start_hour or start_hour >= self.end_hour)
