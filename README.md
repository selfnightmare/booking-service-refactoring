# Booking Service Refactoring (v1 → v2)

Экзаменационный проект по рефакторингу легаси-сервиса бронирования ресурсов (`desk`, `room`, `hall`, `vip`, `event`) с настройкой автоматических проверок качества кода (Ruff, pytest, `pre-commit` hook) и инженерного процесса в Git/GitHub.

## Цели рефакторинга

В исходной версии `v1` (`legacy_booking.py`) намеренно собраны все классические проблемы легаси-кода:
- God-функция `run_booking_system()` (> 50 строк), смешивающая I/O, валидацию, расчёт стоимости и хранение;
- сложная цепочка `if / elif / else` (высокая цикломатическая сложность `C901 = 24`);
- магические числа и строки прямо внутри вычислений;
- дублирование проверок пересечений слотов;
- опасные конструкции Python (`bookings=[]`, голый `except:`, открытие файлов без `with`);
- отсутствие аннотаций типов, устаревшее `%`-форматирование и неиспользуемый импорт `os`;
- нулевая тестируемость из-за жёсткой привязки к `input()`, `print()` и глобальному пути к JSON.

В финальной версии `v2` (`src/booking_service/`) код декомпозирован на слои:
- `models.py` — `dataclass`-модели (`BookingRequest`, `Booking`), `Enum` статусов и доменные исключения;
- `pricing.py` — паттерн **Стратегия (`HourlyRateStrategy`)** и словарь диспетчеризации `PRICING_STRATEGIES` вместо длинных `if / elif`;
- `repository.py` — абстракция хранения (`InMemoryBookingRepository` для тестов и `JsonBookingRepository` с безопасным `with`);
- `service.py` — чистая бизнес-логика `BookingService` без привязки к вводу/выводу;
- `main.py` — тонкий CLI-адаптер.

## Структура проекта

```text
booking-service-refactoring/
├── scripts/
│   └── install-hooks.sh           # установка .git/hooks/pre-commit (Ruff + pytest)
├── src/
│   └── booking_service/
│       ├── __init__.py
│       ├── main.py                # точка входа CLI
│       ├── models.py              # dataclass-модели и исключения
│       ├── pricing.py             # паттерн Стратегия для расчёта стоимости
│       ├── repository.py          # слой хранения данных (InMemory / JSON)
│       └── service.py             # бизнес-логика бронирования
├── tests/
│   └── test_booking_service.py    # 9 модульных тестов pytest
├── legacy_booking.py              # исходный монолит v1 (первый коммит в main)
├── pyproject.toml                 # конфигурация Ruff и pytest
└── README.md
```

## Установка и запуск

### 1. Виртуальное окружение и зависимости

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install ruff pytest radon
```

**Linux / macOS / Git Bash:**
```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install ruff pytest radon
```

### 2. Запуск сервиса (v2)

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src"; python -m booking_service.main
```

**Linux / macOS / Git Bash:**
```bash
PYTHONPATH=src python -m booking_service.main
```

## Запуск тестов и проверок качества

### Модульные тесты (`pytest`)

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src"; python -m pytest -v
```

**Linux / macOS / Git Bash:**
```bash
PYTHONPATH=src python -m pytest -v
```

### Линтинг и форматирование (`Ruff`)

```bash
ruff check .
ruff format --check .
```

*(Файл `legacy_booking.py` исключён в `pyproject.toml`, чтобы сохранить исходную версию `v1` нетронутой.)*

### Метрики цикломатической сложности (`radon`)

```bash
radon cc -s -a legacy_booking.py
radon cc -s -a src/
```

## Настройка Quality Gate (`pre-commit` hook)

Скрипт `scripts/install-hooks.sh` устанавливает локальный Git-хук `.git/hooks/pre-commit`, который автоматически блокирует коммит при ошибках линтера, форматирования или падении тестов:

```bash
chmod +x scripts/install-hooks.sh
./scripts/install-hooks.sh
```

Хук выполняет три проверки подряд:
1. `ruff check .`
2. `ruff format --check .`
3. `PYTHONPATH=src python -m pytest`

### Демонстрация блокировки «грязного» коммита (для защиты)

1. Временно добавьте ошибку стиля (например, неиспользуемый импорт) в любой файл внутри `src/` или `tests/` либо сломайте проверку в тесте.
2. Выполните:
   ```bash
   git add .
   git commit -m "test: dirty commit"
   ```
3. Хук `pre-commit` прервёт коммит с ненулевым кодом возврата.
4. Откатите тестовое изменение (`git reset` и `git checkout -- .`).

## Метрики качества: Было (v1) / Стало (v2)

| Метрика | Было (`v1` — `legacy_booking.py`) | Стало (`v2` — `src/booking_service` и `tests/`) |
| :--- | :--- | :--- |
| Предупреждения Ruff (`ruff check`) | `11` (`F401`, `SIM115` ×2, `UP015`, `E722`, `C901`, `B006`, `SIM102`, `UP031` ×3) | `0` |
| Форматирование (`ruff format --check`) | Не соответствует (требуется правка) | `0` файлов требуют изменений |
| Макс. цикломатическая сложность (`C901` / `radon cc`) | `24` (`run_booking_system`) | `<= 10` *(проходит лимит `C901`)* |
| Количество модулей | `1` (`legacy_booking.py`) | `5` (`models.py`, `pricing.py`, `repository.py`, `service.py`, `main.py`) |
| Автотесты (`pytest`) | `0` | `9` тестов (позитивные, скидки/промо, границы `0..24`, конфликты, отмена, валидация, JSON) |
| Типизация (`type hints`) | Отсутствует | Полная аннотация типов |