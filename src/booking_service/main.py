from pathlib import Path

from booking_service.models import BookingError, BookingRequest
from booking_service.repository import JsonBookingRepository
from booking_service.service import BookingService


def main(db_path: Path = Path("data/bookings.json")) -> None:
    service = BookingService(repository=JsonBookingRepository(db_path))
    while True:
        print("1 - создать бронь, 2 - отменить, 3 - список, 0 - выход")
        cmd = input("Выбор: ").strip()
        if cmd == "0":
            break
        if cmd == "1":
            try:
                user = input("Пользователь: ").strip()
                resource = input("Ресурс (desk/room/hall/vip/event): ").strip()
                start_hour = int(input("Начало (час 0-23): "))
                end_hour = int(input("Конец (час 1-24): "))
                promo = input("Промокод (или пусто): ").strip() or None
                request = BookingRequest(
                    user=user,
                    resource=resource,
                    start_hour=start_hour,
                    end_hour=end_hour,
                    promo_code=promo,
                )
                created = service.create_booking(request)
                print(f"Создана бронь #{created.id} на сумму {created.price:.2f}")
            except (ValueError, BookingError) as exc:
                print(f"Ошибка: {exc}")
        elif cmd == "2":
            try:
                booking_id = int(input("ID брони: "))
                cancelled = service.cancel_booking(booking_id)
                print(f"Бронь #{cancelled.id} отменена")
            except (ValueError, BookingError) as exc:
                print(f"Ошибка: {exc}")
        elif cmd == "3":
            for b in service.list_bookings():
                print(
                    f"#{b.id} | {b.user} | {b.resource} | "
                    f"{b.start_hour}-{b.end_hour} | {b.price:.2f} | {b.status.value}"
                )
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    main()
