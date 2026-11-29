# Skyscanner Back-End (БД, варіант 77)

Лабораторна робота №4: REST API на **Flask + SQLAlchemy** для бази даних Skyscanner у **MySQL**.
Архітектура шарами: `domain` (моделі + DTO) → `dao` (робота з БД) → `service` (бізнес-логіка, валідація) → `controller` (REST) → `route` (реєстрація).

## Запуск

1. Створити базу даних (скрипт можна запускати повторно):
   ```
   mysql -u root -p < data.sql
   ```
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
