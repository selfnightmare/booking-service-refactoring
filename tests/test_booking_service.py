from pathlib import Path

import pytest

from booking_service.models import (
    BookingNotFoundError,
    BookingRequest,
    BookingStatus,
    SlotConflictError,
    ValidationError,
)
from booking_service.repository import InMemoryBookingRepository, JsonBookingRepository
from booking_service.service import BookingService


def make_service() -> BookingService:
    return BookingService(repository=InMemoryBookingRepository())


def test_create_booking_success() -> None:
    service = make_service()
    booking = service.create_booking(
        BookingRequest(user="Анна", resource="desk", start_hour=9, end_hour=12)
    )
    assert booking.id == 1
    assert booking.price == 1500.0
    assert booking.status == BookingStatus.CONFIRMED


def test_bulk_discount_and_promo_code() -> None:
    service = make_service()
    booking = service.create_booking(
        BookingRequest(
            user="Максим",
            resource="room",
            start_hour=10,
            end_hour=14,
            promo_code="STUDENT10",
        )
    )
    # 4 часа * 1500 = 6000 -> -10% (5400) -> STUDENT10 -10% (4860)
    assert booking.price == 4860.0


def test_boundary_hours_0_to_24() -> None:
    service = make_service()
    booking = service.create_booking(
        BookingRequest(user="Ночной гость", resource="vip", start_hour=0, end_hour=24)
    )
    assert booking.start_hour == 0
    assert booking.end_hour == 24
    assert booking.price == 145000.0


def test_adjacent_slots_do_not_conflict() -> None:
    service = make_service()
    service.create_booking(
        BookingRequest(user="Игрок 1", resource="room", start_hour=10, end_hour=12)
    )
    second = service.create_booking(
        BookingRequest(user="Игрок 2", resource="room", start_hour=12, end_hour=14)
    )
    assert second.id == 2


def test_overlapping_slot_raises_conflict_error() -> None:
    service = make_service()
    service.create_booking(
        BookingRequest(user="Игрок 1", resource="room", start_hour=10, end_hour=13)
    )
    with pytest.raises(SlotConflictError):
        service.create_booking(
            BookingRequest(user="Игрок 2", resource="room", start_hour=12, end_hour=15)
        )


def test_cancel_booking_frees_slot() -> None:
    service = make_service()
    first = service.create_booking(
        BookingRequest(user="Игрок 1", resource="desk", start_hour=10, end_hour=12)
    )
    cancelled = service.cancel_booking(first.id)
    assert cancelled.status == BookingStatus.CANCELLED

    replacement = service.create_booking(
        BookingRequest(user="Игрок 2", resource="desk", start_hour=10, end_hour=12)
    )
    assert replacement.id == 2


@pytest.mark.parametrize(
    ("user", "resource", "start_hour", "end_hour"),
    [
        ("", "desk", 10, 11),
        ("   ", "desk", 10, 11),
        ("Олег", "unknown", 10, 11),
        ("Олег", "desk", -1, 11),
        ("Олег", "desk", 10, 25),
        ("Олег", "desk", 14, 14),
        ("Олег", "desk", 16, 12),
    ],
)
def test_invalid_inputs_raise_validation_error(
    user: str, resource: str, start_hour: int, end_hour: int
) -> None:
    service = make_service()
    with pytest.raises(ValidationError):
        service.create_booking(
            BookingRequest(
                user=user,
                resource=resource,
                start_hour=start_hour,
                end_hour=end_hour,
            )
        )


def test_cancel_missing_booking_raises_not_found() -> None:
    service = make_service()
    with pytest.raises(BookingNotFoundError):
        service.cancel_booking(999)


def test_json_repository_roundtrip(tmp_path: Path) -> None:
    db_file = tmp_path / "bookings.json"
    service = BookingService(repository=JsonBookingRepository(db_file))
    created = service.create_booking(
        BookingRequest(user="Клиент", resource="hall", start_hour=11, end_hour=13)
    )

    reloaded_service = BookingService(repository=JsonBookingRepository(db_file))
    items = reloaded_service.list_bookings()
    assert len(items) == 1
    assert items[0].id == created.id
    assert items[0].price == 8000.0
