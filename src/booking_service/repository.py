import json
from pathlib import Path
from typing import Protocol

from booking_service.models import Booking, BookingStatus


class BookingRepository(Protocol):
    def list_all(self) -> list[Booking]: ...
    def save_all(self, bookings: list[Booking]) -> None: ...


class InMemoryBookingRepository:
    def __init__(self, initial: list[Booking] | None = None) -> None:
        self._bookings: list[Booking] = list(initial) if initial else []

    def list_all(self) -> list[Booking]:
        return list(self._bookings)

    def save_all(self, bookings: list[Booking]) -> None:
        self._bookings = list(bookings)


class JsonBookingRepository:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path

    def list_all(self) -> list[Booking]:
        if not self._file_path.exists():
            return []
        with self._file_path.open("r", encoding="utf-8") as handle:
            raw_items = json.load(handle)

        return [
            Booking(
                id=int(item["id"]),
                user=str(item["user"]),
                resource=str(item["resource"]),
                start_hour=int(item["start_hour"]),
                end_hour=int(item["end_hour"]),
                price=float(item["price"]),
                status=BookingStatus(item["status"]),
            )
            for item in raw_items
        ]

    def save_all(self, bookings: list[Booking]) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [
            {
                "id": b.id,
                "user": b.user,
                "resource": b.resource,
                "start_hour": b.start_hour,
                "end_hour": b.end_hour,
                "price": b.price,
                "status": b.status.value,
            }
            for b in bookings
        ]
        with self._file_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
