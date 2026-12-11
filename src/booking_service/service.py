from booking_service.models import (
    Booking,
    BookingNotFoundError,
    BookingRequest,
    BookingStatus,
    SlotConflictError,
    ValidationError,
)
from booking_service.pricing import PRICING_STRATEGIES, calculate_price
from booking_service.repository import BookingRepository

MIN_HOUR = 0
MAX_HOUR = 24


class BookingService:
    def __init__(self, repository: BookingRepository) -> None:
        self._repository = repository

    def create_booking(self, request: BookingRequest) -> Booking:
        self._validate_request(request)
        bookings = self._repository.list_all()

        for existing in bookings:
            if existing.overlaps(request.resource, request.start_hour, request.end_hour):
                raise SlotConflictError(
                    f"Resource '{request.resource}' is already booked for "
                    f"{request.start_hour}-{request.end_hour}"
                )

        price = calculate_price(
            resource=request.resource,
            hours=request.duration_hours,
            promo_code=request.promo_code,
        )
        next_id = max((b.id for b in bookings), default=0) + 1
        booking = Booking(
            id=next_id,
            user=request.user.strip(),
            resource=request.resource,
            start_hour=request.start_hour,
            end_hour=request.end_hour,
            price=price,
            status=BookingStatus.CONFIRMED,
        )
        bookings.append(booking)
        self._repository.save_all(bookings)
        return booking

    def cancel_booking(self, booking_id: int) -> Booking:
        bookings = self._repository.list_all()
        for booking in bookings:
            if booking.id == booking_id:
                booking.status = BookingStatus.CANCELLED
                self._repository.save_all(bookings)
                return booking
        raise BookingNotFoundError(f"Booking #{booking_id} not found")

    def list_bookings(self) -> list[Booking]:
        return self._repository.list_all()

    @staticmethod
    def _validate_request(request: BookingRequest) -> None:
        if not request.user or not request.user.strip():
            raise ValidationError("User name must not be empty")
        if request.resource not in PRICING_STRATEGIES:
            raise ValidationError(f"Unsupported resource: {request.resource}")
        if request.start_hour < MIN_HOUR or request.end_hour > MAX_HOUR:
            raise ValidationError("Hours must be within 0..24")
        if request.start_hour >= request.end_hour:
            raise ValidationError("Start hour must be earlier than end hour")
