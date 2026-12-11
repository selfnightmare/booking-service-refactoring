import json
import os

DB_FILE = "bookings_v1.json"
debug_flag = True


def load_data():
    try:
        f = open(DB_FILE, "r", encoding="utf-8")
        data = json.load(f)
        f.close()
        return data
    except:
        return []


def save_data(data):
    f = open(DB_FILE, "w", encoding="utf-8")
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.close()


def run_booking_system(bookings=[]):
    while True:
        print("1 - создать бронь, 2 - отменить, 3 - список, 0 - выход")
        cmd = input("Выбор: ").strip()
        if cmd == "0":
            break
        elif cmd == "1":
            user = input("Пользователь: ").strip()
            room = input("Ресурс (desk/room/hall/vip/event): ").strip()
            start = int(input("Начало (час 0-23): "))
            end = int(input("Конец (час 1-24): "))
            promo = input("Промокод (или пусто): ").strip()

            if not user or start < 0 or end > 24 or start >= end:
                print("Ошибка входных данных")
                continue

            conflict = False
            for b in bookings:
                if b["room"] == room and b["status"] == "CONFIRMED":
                    if not (end <= b["start"] or start >= b["end"]):
                        conflict = True
                        break
            if conflict:
                print("Слот уже занят")
                continue

            hours = end - start
            if room == "desk":
                price = hours * 500
            elif room == "room":
                price = hours * 1500
                if hours >= 4:
                    price = price * 0.9
            elif room == "hall":
                price = hours * 4000
                if promo == "TEAM15":
                    price = price * 0.85
            elif room == "vip":
                price = hours * 6000 + 1000
            elif room == "event":
                price = hours * 10000
                if hours > 6:
                    price = price * 0.8
            else:
                print("Неизвестный ресурс")
                continue

            if promo == "STUDENT10":
                price = price * 0.9

            booking_id = len(bookings) + 1
            item = {
                "id": booking_id,
                "user": user,
                "room": room,
                "start": start,
                "end": end,
                "price": round(price, 2),
                "status": "CONFIRMED",
            }
            bookings.append(item)
            save_data(bookings)
            print("Создана бронь #%d на сумму %.2f" % (booking_id, item["price"]))
        elif cmd == "2":
            bid = int(input("ID брони: "))
            found = False
            for b in bookings:
                if b["id"] == bid:
                    b["status"] = "CANCELLED"
                    found = True
                    break
            if found:
                save_data(bookings)
                print("Бронь %d отменена" % bid)
            else:
                print("Бронь не найдена")
        elif cmd == "3":
            for b in bookings:
                print(
                    "#%d | %s | %s | %d-%d | %.2f | %s"
                    % (
                        b["id"],
                        b["user"],
                        b["room"],
                        b["start"],
                        b["end"],
                        b["price"],
                        b["status"],
                    )
                )
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    existing = load_data()
    run_booking_system(existing)