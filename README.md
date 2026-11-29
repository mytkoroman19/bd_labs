# Skyscanner Back-End (БД, варіант 77)

Лабораторні роботи №4–5: REST API на **Flask + SQLAlchemy** для бази даних Skyscanner у **MySQL**.
Архітектура шарами: `domain` (моделі + DTO) → `dao` (робота з БД) → `service` (бізнес-логіка, валідація) → `controller` (REST) → `route` (реєстрація).

## Запуск

1. Створити базу даних (скрипт можна запускати повторно):
   ```
   mysql -u root -p < data.sql
   mysql -u root -p < lab5.sql
   ```
   `lab5.sql` додає таблиці, тригери, процедури й функцію лабораторної №5.
2. Вказати свій логін і пароль MySQL у `app/config/app.yml` (або змінна оточення `DATABASE_URL`).
3. Встановити залежності й запустити:
   ```
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python app/app.py
   ```
4. API: `http://127.0.0.1:5000`. Для Postman імпортувати `postman_collection.json`.

Тести (SQLite у пам'яті, MySQL не потрібен): `python -m pytest tests`

## Структура

```
data.sql                     створення та заповнення БД skyscanner
lab5.sql                     ЛР5: нові таблиці, тригери, процедури, функція, курсор
app/
  app.py                     точка входу
  config/app.yml             налаштування (MySQL, Flask)
  my_project/
    __init__.py              create_app(), обробка помилок
    auth/
      domain/models.py       моделі таблиць + to_dto()
      dao/                   GeneralDAO + DAO кожної таблиці + DAO зв'язків M:N
      service/               GeneralService (валідація, CRUD, M:1) + сервіси M:N
      controller/            crud.py (фабрика CRUD-маршрутів) + контролери таблиць
      route/                 реєстрація Blueprint-ів
tests/test_api.py            автотести API
postman_collection.json      запити для Postman
```

## Ендпоїнти

| Ресурс | CRUD | M:1 (батько → діти) | M:N |
|---|---|---|---|
| `/countries` | GET, POST, GET/PUT/DELETE `/<id>` | `/countries/<id>/cities`, `/countries/<id>/airlines` | |
| `/cities` | так | `/cities/<id>/airports` | |
| `/airports` | так | `/airports/<id>/departures`, `/airports/<id>/arrivals` | `/airports/<id>/airlines` |
| `/airlines` | так | `/airlines/<id>/flights` | `/airlines/<id>/airports` (GET, POST, DELETE `/<airport_id>`) |
| `/aircraft-models` | так | `/aircraft-models/<id>/flights` | |
| `/flights` | так | `/flights/<id>/baggage`, `/flights/<id>/tickets` | `/flights/<id>/bookings`, `/flights/<id>/connections` |
| `/baggage-allowances` | так | | |
| `/users` | так | `/users/<id>/passengers`, `/users/<id>/bookings` | |
| `/passengers` | так | `/passengers/<id>/tickets` | |
| `/bookings` | так | `/bookings/<id>/payments`, `/bookings/<id>/tickets` | `/bookings/<id>/flights` (GET, POST, DELETE `/<flight_id>`) |
| `/tickets` | так | | |
| `/payments` | так | | |

Для кожного M:1 і M:N є також варіант «для всіх записів»: `/countries/cities`, `/airlines/airports`, `/bookings/flights` тощо.

Коди відповідей: `200`, `201 Created`, `204 No Content`, `400` (невалідні дані), `404`, `409` (порушення зовнішніх ключів / унікальності).

## Лабораторна робота №5 (збережені процедури, тригери)

**Нова таблиця з тригерами замість FK:** `airline_reviews` (1:M до `airlines`). Тригери:
- `trg_airline_reviews_bi` / `trg_airline_reviews_bu`: перевіряють, що `airline_id` існує;
- `trg_airlines_bd_reviews`: забороняють видалити авіакомпанію, у якої є відгуки;
- `trg_airlines_bu_reviews`: забороняють змінити її id, поки є відгуки.

**Процедури та функція:**

| Пункт | Об'єкт БД | Ендпоїнт |
|---|---|---|
| a | `sp_insert_aircraft_model(manufacturer, model_name, seat_capacity)` | `POST /procedures/aircraft-models` |
| b | `sp_add_airline_base_airport(airline_name, airport_name, is_hub, since_date)`: M:N за назвами | `POST /procedures/airline-airports` |
| c | `sp_insert_noname_batch()`: 10 рядків `Noname1…Noname10` | `POST /procedures/noname-batch` |
| d | `fn_flight_price_stat(stat)` + `sp_flight_price_stat(stat)` (MAX/MIN/SUM/AVG по `flights.base_price`) | `GET /procedures/price-stat?stat=AVG` |
| e | `sp_split_airlines_random()`: курсор, 2 таблиці з міткою часу, випадковий розподіл рядків | `POST /procedures/split-airlines` |

**Тригери:**
- `trg_countries_bd_forbid`: заборона видалення з `countries`;
- `trg_users_bi_letter` / `trg_users_bu_letter`: перша літера `email` = перша літера `first_name`;
- `trg_flights_au_log`: після зміни статусу або ціни рейсу пише рядок у `flights_update_log`.

**Додаткові ендпоїнти:**
- `/reviews`: CRUD відгуків;
- `/airlines/<id>/reviews`: відгуки однієї авіакомпанії;
- `/airlines/reviews`: відгуки всіх авіакомпаній;
- `GET /logs/flights-updates`: журнал змін рейсів.

Відмова тригера (`SIGNAL SQLSTATE '45000'`) повертає `409` з текстом повідомлення.
