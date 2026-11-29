-- Лабораторні роботи №4-5, варіант 77: Skyscanner
-- Створення БД skyscanner, заповнення даними та індекси (на основі ЛР3).
-- Скрипт можна запускати декілька разів підряд.

CREATE DATABASE IF NOT EXISTS skyscanner
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;
USE skyscanner;

-- Видалення таблиць (у зворотному до створення порядку)
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS booking_segments;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS passengers;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS baggage_allowances;
DROP TABLE IF EXISTS flight_connections;
DROP TABLE IF EXISTS flights;
DROP TABLE IF EXISTS aircraft_models;
DROP TABLE IF EXISTS airline_base_airports;
DROP TABLE IF EXISTS airlines;
DROP TABLE IF EXISTS airports;
DROP TABLE IF EXISTS cities;
DROP TABLE IF EXISTS countries;

-- =====================================================================
-- СТВОРЕННЯ ТАБЛИЦЬ
-- =====================================================================

CREATE TABLE countries (
  country_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  iso_code     CHAR(2)      NOT NULL,
  name         VARCHAR(100) NOT NULL,
  PRIMARY KEY (country_id),
  UNIQUE KEY uq_countries_iso (iso_code),
  UNIQUE KEY uq_countries_name (name)
) ENGINE = InnoDB;

-- timezone перенесено з airports у cities (3НФ: часовий пояс залежить від міста)
CREATE TABLE cities (
  city_id      INT UNSIGNED NOT NULL AUTO_INCREMENT,
  country_id   INT UNSIGNED NOT NULL,
  name         VARCHAR(100) NOT NULL,
  timezone     VARCHAR(64)  NOT NULL,
  PRIMARY KEY (city_id),
  UNIQUE KEY uq_cities_country_name (country_id, name),
  CONSTRAINT fk_cities_country FOREIGN KEY (country_id)
    REFERENCES countries (country_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE airports (
  airport_id             INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  iata_code              CHAR(3)           NOT NULL,
  name                   VARCHAR(150)      NOT NULL,
  city_id                INT UNSIGNED      NOT NULL,
  min_connection_minutes SMALLINT UNSIGNED NOT NULL DEFAULT 45,
  PRIMARY KEY (airport_id),
  UNIQUE KEY uq_airports_iata (iata_code),
  CONSTRAINT fk_airports_city FOREIGN KEY (city_id)
    REFERENCES cities (city_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE airlines (
  airline_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  iata_code    CHAR(2)      NOT NULL,
  name         VARCHAR(150) NOT NULL,
  country_id   INT UNSIGNED NOT NULL,
  website      VARCHAR(255) NULL,
  PRIMARY KEY (airline_id),
  UNIQUE KEY uq_airlines_iata (iata_code),
  CONSTRAINT fk_airlines_country FOREIGN KEY (country_id)
    REFERENCES countries (country_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

-- Базові аеропорти авіакомпаній (зв'язок M:M)
CREATE TABLE airline_base_airports (
  airline_id   INT UNSIGNED NOT NULL,
  airport_id   INT UNSIGNED NOT NULL,
  is_hub       BOOLEAN      NOT NULL DEFAULT FALSE,
  since_date   DATE         NULL,
  PRIMARY KEY (airline_id, airport_id),
  CONSTRAINT fk_aba_airline FOREIGN KEY (airline_id)
    REFERENCES airlines (airline_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_aba_airport FOREIGN KEY (airport_id)
    REFERENCES airports (airport_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE aircraft_models (
  aircraft_model_id INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  manufacturer      VARCHAR(100)      NOT NULL,
  model_name        VARCHAR(100)      NOT NULL,
  seat_capacity     SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (aircraft_model_id),
  UNIQUE KEY uq_aircraft_models (manufacturer, model_name),
  CONSTRAINT chk_aircraft_capacity CHECK (seat_capacity > 0)
) ENGINE = InnoDB;

CREATE TABLE flights (
  flight_id            INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  airline_id           INT UNSIGNED  NOT NULL,
  flight_number        VARCHAR(8)    NOT NULL,
  departure_airport_id INT UNSIGNED  NOT NULL,
  arrival_airport_id   INT UNSIGNED  NOT NULL,
  departure_time       DATETIME      NOT NULL,
  arrival_time         DATETIME      NOT NULL,
  aircraft_model_id    INT UNSIGNED  NOT NULL,
  base_price           DECIMAL(10,2) NOT NULL,
  status ENUM('SCHEDULED','DELAYED','CANCELLED','DEPARTED','LANDED')
                       NOT NULL DEFAULT 'SCHEDULED',
  PRIMARY KEY (flight_id),
  UNIQUE KEY uq_flights_number_departure (flight_number, departure_time),
  CONSTRAINT fk_flights_airline FOREIGN KEY (airline_id)
    REFERENCES airlines (airline_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_flights_dep_airport FOREIGN KEY (departure_airport_id)
    REFERENCES airports (airport_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  CONSTRAINT fk_flights_arr_airport FOREIGN KEY (arrival_airport_id)
    REFERENCES airports (airport_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  CONSTRAINT fk_flights_aircraft FOREIGN KEY (aircraft_model_id)
    REFERENCES aircraft_models (aircraft_model_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_flights_airports CHECK (departure_airport_id <> arrival_airport_id),
  CONSTRAINT chk_flights_times    CHECK (arrival_time > departure_time),
  CONSTRAINT chk_flights_price    CHECK (base_price >= 0)
) ENGINE = InnoDB;

-- Connected flights: рейси, які можна поєднати в пересадку
CREATE TABLE flight_connections (
  inbound_flight_id  INT UNSIGNED NOT NULL,
  outbound_flight_id INT UNSIGNED NOT NULL,
  is_protected       BOOLEAN      NOT NULL DEFAULT FALSE,
  PRIMARY KEY (inbound_flight_id, outbound_flight_id),
  CONSTRAINT fk_fc_inbound FOREIGN KEY (inbound_flight_id)
    REFERENCES flights (flight_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  CONSTRAINT fk_fc_outbound FOREIGN KEY (outbound_flight_id)
    REFERENCES flights (flight_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
  CONSTRAINT chk_fc_different CHECK (inbound_flight_id <> outbound_flight_id)
) ENGINE = InnoDB;

CREATE TABLE baggage_allowances (
  baggage_allowance_id INT UNSIGNED     NOT NULL AUTO_INCREMENT,
  flight_id            INT UNSIGNED     NOT NULL,
  travel_class ENUM('ECONOMY','PREMIUM_ECONOMY','BUSINESS') NOT NULL,
  cabin_bag_kg         TINYINT UNSIGNED NOT NULL,
  checked_bag_kg       TINYINT UNSIGNED NOT NULL DEFAULT 0,
  checked_bag_pieces   TINYINT UNSIGNED NOT NULL DEFAULT 0,
  extra_bag_fee        DECIMAL(8,2)     NOT NULL DEFAULT 0.00,
  PRIMARY KEY (baggage_allowance_id),
  UNIQUE KEY uq_baggage_flight_class (flight_id, travel_class),
  CONSTRAINT fk_baggage_flight FOREIGN KEY (flight_id)
    REFERENCES flights (flight_id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB;

CREATE TABLE users (
  user_id       INT UNSIGNED NOT NULL AUTO_INCREMENT,
  email         VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  first_name    VARCHAR(100) NOT NULL,
  last_name     VARCHAR(100) NOT NULL,
  phone         VARCHAR(20)  NULL,
  date_of_birth DATE         NULL,
  country_id    INT UNSIGNED NULL,
  created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_users_email (email),
  CONSTRAINT fk_users_country FOREIGN KEY (country_id)
    REFERENCES countries (country_id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE = InnoDB;

CREATE TABLE passengers (
  passenger_id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id                INT UNSIGNED NOT NULL,
  first_name             VARCHAR(100) NOT NULL,
  last_name              VARCHAR(100) NOT NULL,
  date_of_birth          DATE         NOT NULL,
  passport_number        VARCHAR(20)  NOT NULL,
  nationality_country_id INT UNSIGNED NOT NULL,
  PRIMARY KEY (passenger_id),
  UNIQUE KEY uq_passengers_passport (nationality_country_id, passport_number),
  CONSTRAINT fk_passengers_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_passengers_nationality FOREIGN KEY (nationality_country_id)
    REFERENCES countries (country_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

-- Загальна сума бронювання не зберігається (обчислюється з tickets) - 3НФ
CREATE TABLE bookings (
  booking_id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
  booking_reference CHAR(6)      NOT NULL,
  user_id           INT UNSIGNED NOT NULL,
  created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  currency          CHAR(3)      NOT NULL DEFAULT 'EUR',
  status ENUM('PENDING','CONFIRMED','CANCELLED','COMPLETED')
                    NOT NULL DEFAULT 'PENDING',
  PRIMARY KEY (booking_id),
  UNIQUE KEY uq_bookings_reference (booking_reference),
  CONSTRAINT fk_bookings_user FOREIGN KEY (user_id)
    REFERENCES users (user_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB;

CREATE TABLE booking_segments (
  booking_id    INT UNSIGNED     NOT NULL,
  segment_order TINYINT UNSIGNED NOT NULL,
  flight_id     INT UNSIGNED     NOT NULL,
  PRIMARY KEY (booking_id, segment_order),
  UNIQUE KEY uq_segments_booking_flight (booking_id, flight_id),
  CONSTRAINT fk_segments_booking FOREIGN KEY (booking_id)
    REFERENCES bookings (booking_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_segments_flight FOREIGN KEY (flight_id)
    REFERENCES flights (flight_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_segments_order CHECK (segment_order >= 1)
) ENGINE = InnoDB;

CREATE TABLE tickets (
  ticket_id     INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  ticket_number CHAR(13)      NOT NULL,
  booking_id    INT UNSIGNED  NOT NULL,
  flight_id     INT UNSIGNED  NOT NULL,
  passenger_id  INT UNSIGNED  NOT NULL,
  travel_class ENUM('ECONOMY','PREMIUM_ECONOMY','BUSINESS') NOT NULL DEFAULT 'ECONOMY',
  seat_number   VARCHAR(4)    NULL,
  price         DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (ticket_id),
  UNIQUE KEY uq_tickets_number (ticket_number),
  UNIQUE KEY uq_tickets_flight_seat (flight_id, seat_number),
  UNIQUE KEY uq_tickets_booking_flight_pax (booking_id, flight_id, passenger_id),
  CONSTRAINT fk_tickets_segment FOREIGN KEY (booking_id, flight_id)
    REFERENCES booking_segments (booking_id, flight_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_tickets_baggage FOREIGN KEY (flight_id, travel_class)
    REFERENCES baggage_allowances (flight_id, travel_class) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_tickets_passenger FOREIGN KEY (passenger_id)
    REFERENCES passengers (passenger_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_tickets_price CHECK (price >= 0)
) ENGINE = InnoDB;

CREATE TABLE payments (
  payment_id      INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  booking_id      INT UNSIGNED  NOT NULL,
  amount          DECIMAL(10,2) NOT NULL,
  method ENUM('CARD','APPLE_PAY','GOOGLE_PAY','PAYPAL') NOT NULL,
  status ENUM('PENDING','SUCCEEDED','FAILED','REFUNDED') NOT NULL DEFAULT 'PENDING',
  transaction_ref VARCHAR(64)   NOT NULL,
  paid_at         DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (payment_id),
  UNIQUE KEY uq_payments_transaction (transaction_ref),
  CONSTRAINT fk_payments_booking FOREIGN KEY (booking_id)
    REFERENCES bookings (booking_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_payments_amount CHECK (amount > 0)
) ENGINE = InnoDB;

-- =====================================================================
-- ДОДАТКОВІ ІНДЕКСИ
-- =====================================================================

-- 1. Пошук рейсів "звідки - куди - коли" (головний сценарій Skyscanner)
CREATE INDEX idx_flights_search ON flights (departure_airport_id, arrival_airport_id, departure_time);

-- 2. Пошук і сортування рейсів за датою вильоту
CREATE INDEX idx_flights_departure_time ON flights (departure_time);

-- 3. Фільтр рейсів за розміром дозволеного багажу (запити ЛР2: багаж > 20 кг, максимум багажу)
CREATE INDEX idx_baggage_checked_kg ON baggage_allowances (checked_bag_kg);

-- 4. Історія покупок користувача, відсортована за датою
CREATE INDEX idx_bookings_user_created ON bookings (user_id, created_at);

-- 5. Пошук користувачів за прізвищем та ім'ям
CREATE INDEX idx_users_name ON users (last_name, first_name);

-- 6. Фільтр оплат за статусом
CREATE INDEX idx_payments_status ON payments (status);

-- =====================================================================
-- ЗАПОВНЕННЯ ДАНИМИ (від батьківських таблиць до дочірніх)
-- =====================================================================

INSERT INTO countries (country_id, iso_code, name) VALUES
  (1, 'UA', 'Ukraine'),
  (2, 'PL', 'Poland'),
  (3, 'DE', 'Germany'),
  (4, 'GB', 'United Kingdom'),
  (5, 'FR', 'France'),
  (6, 'NL', 'Netherlands'),
  (7, 'TR', 'Turkey'),
  (8, 'AT', 'Austria'),
  (9, 'ES', 'Spain'),
  (10, 'IT', 'Italy'),
  (11, 'CZ', 'Czechia'),
  (12, 'US', 'United States');

INSERT INTO cities (city_id, country_id, name, timezone) VALUES
  (1, 1, 'Lviv', 'Europe/Kyiv'),
  (2, 1, 'Kyiv', 'Europe/Kyiv'),
  (3, 2, 'Warsaw', 'Europe/Warsaw'),
  (4, 2, 'Krakow', 'Europe/Warsaw'),
  (5, 2, 'Rzeszow', 'Europe/Warsaw'),
  (6, 3, 'Munich', 'Europe/Berlin'),
  (7, 3, 'Frankfurt', 'Europe/Berlin'),
  (8, 4, 'London', 'Europe/London'),
  (9, 5, 'Paris', 'Europe/Paris'),
  (10, 6, 'Amsterdam', 'Europe/Amsterdam'),
  (11, 7, 'Istanbul', 'Europe/Istanbul'),
  (12, 8, 'Vienna', 'Europe/Vienna'),
  (13, 9, 'Madrid', 'Europe/Madrid'),
  (14, 10, 'Rome', 'Europe/Rome'),
  (15, 11, 'Prague', 'Europe/Prague');

INSERT INTO airports (airport_id, iata_code, name, city_id, min_connection_minutes) VALUES
  (1, 'WAW', 'Warsaw Chopin Airport', 3, 35),
  (2, 'KRK', 'Krakow John Paul II International Airport', 4, 30),
  (3, 'RZE', 'Rzeszow-Jasionka Airport', 5, 30),
  (4, 'MUC', 'Munich Airport', 6, 30),
  (5, 'FRA', 'Frankfurt Airport', 7, 45),
  (6, 'LHR', 'London Heathrow Airport', 8, 60),
  (7, 'CDG', 'Paris Charles de Gaulle Airport', 9, 60),
  (8, 'AMS', 'Amsterdam Airport Schiphol', 10, 40),
  (9, 'IST', 'Istanbul Airport', 11, 60),
  (10, 'VIE', 'Vienna International Airport', 12, 30),
  (11, 'MAD', 'Adolfo Suarez Madrid-Barajas Airport', 13, 45),
  (12, 'FCO', 'Rome Fiumicino Airport', 14, 45),
  (13, 'PRG', 'Vaclav Havel Airport Prague', 15, 30);

INSERT INTO airlines (airline_id, iata_code, name, country_id, website) VALUES
  (1, 'LO', 'LOT Polish Airlines', 2, 'https://www.lot.com'),
  (2, 'LH', 'Lufthansa', 3, 'https://www.lufthansa.com'),
  (3, 'KL', 'KLM Royal Dutch Airlines', 6, 'https://www.klm.com'),
  (4, 'TK', 'Turkish Airlines', 7, 'https://www.turkishairlines.com'),
  (5, 'OS', 'Austrian Airlines', 8, 'https://www.austrian.com'),
  (6, 'AF', 'Air France', 5, 'https://www.airfrance.com'),
  (7, 'IB', 'Iberia', 9, 'https://www.iberia.com'),
  (8, 'AZ', 'ITA Airways', 10, 'https://www.ita-airways.com'),
  (9, 'OK', 'Czech Airlines', 11, 'https://www.csa.cz'),
  (10, 'BA', 'British Airways', 4, 'https://www.britishairways.com');

INSERT INTO airline_base_airports (airline_id, airport_id, is_hub, since_date) VALUES
  (1, 1, TRUE, '1929-01-01'),
  (1, 2, FALSE, '2010-04-01'),
  (1, 3, FALSE, '2022-03-01'),
  (2, 5, TRUE, '1955-04-01'),
  (2, 4, TRUE, '1992-05-17'),
  (3, 8, TRUE, '1920-05-17'),
  (4, 9, TRUE, '2019-04-06'),
  (5, 10, TRUE, '1957-09-30'),
  (6, 7, TRUE, '1974-03-08'),
  (7, 11, TRUE, '1927-06-28'),
  (8, 12, TRUE, '2021-10-15'),
  (9, 13, TRUE, '1923-10-06'),
  (10, 6, TRUE, '1974-03-31');

INSERT INTO aircraft_models (aircraft_model_id, manufacturer, model_name, seat_capacity) VALUES
  (1, 'Embraer', 'E195', 120),
  (2, 'Boeing', '737-800', 186),
  (3, 'Airbus', 'A320neo', 180),
  (4, 'Airbus', 'A321neo', 220),
  (5, 'Boeing', '787-9', 294),
  (6, 'Embraer', 'E175', 76),
  (7, 'Airbus', 'A319', 144),
  (8, 'Boeing', '737 MAX 8', 189),
  (9, 'Airbus', 'A350-900', 325),
  (10, 'ATR', '72-600', 70);

INSERT INTO flights (flight_id, airline_id, flight_number, departure_airport_id, arrival_airport_id,
                     departure_time, arrival_time, aircraft_model_id, base_price, status) VALUES
  (1, 1, 'LO3902', 3, 1, '2026-11-15 06:00:00', '2026-11-15 07:00:00', 6, 89.00, 'SCHEDULED'),
  (2, 1, 'LO281', 1, 6, '2026-11-15 08:30:00', '2026-11-15 11:00:00', 2, 149.00, 'SCHEDULED'),
  (3, 2, 'LH1615', 2, 4, '2026-11-15 07:10:00', '2026-11-15 08:40:00', 3, 120.00, 'SCHEDULED'),
  (4, 2, 'LH2472', 4, 6, '2026-11-15 10:00:00', '2026-11-15 11:45:00', 4, 160.00, 'DELAYED'),
  (5, 3, 'KL1996', 2, 8, '2026-11-15 09:00:00', '2026-11-15 11:10:00', 1, 110.00, 'SCHEDULED'),
  (6, 3, 'KL1007', 8, 6, '2026-11-15 12:30:00', '2026-11-15 13:15:00', 2, 95.00, 'SCHEDULED'),
  (7, 4, 'TK1772', 1, 9, '2026-11-16 12:00:00', '2026-11-16 15:20:00', 4, 140.00, 'SCHEDULED'),
  (8, 5, 'OS628', 2, 10, '2026-11-16 06:30:00', '2026-11-16 07:35:00', 1, 85.00, 'SCHEDULED'),
  (9, 5, 'OS251', 10, 7, '2026-11-16 09:00:00', '2026-11-16 11:05:00', 3, 130.00, 'SCHEDULED'),
  (10, 6, 'AF1145', 7, 2, '2026-11-16 14:00:00', '2026-11-16 16:10:00', 3, 135.00, 'SCHEDULED'),
  (11, 1, 'LO3912', 3, 1, '2026-11-16 09:00:00', '2026-11-16 10:00:00', 6, 89.00, 'SCHEDULED'),
  (12, 5, 'OS632', 3, 10, '2026-11-16 07:00:00', '2026-11-16 08:05:00', 6, 95.00, 'SCHEDULED'),
  (13, 10, 'BA854', 6, 1, '2026-11-15 15:00:00', '2026-11-15 18:30:00', 3, 150.00, 'SCHEDULED'),
  (14, 9, 'OK721', 13, 10, '2026-11-16 07:00:00', '2026-11-16 08:00:00', 10, 70.00, 'SCHEDULED');

INSERT INTO flight_connections (inbound_flight_id, outbound_flight_id, is_protected) VALUES
  (1, 2, TRUE),
  (3, 4, TRUE),
  (5, 6, TRUE),
  (8, 9, TRUE),
  (11, 7, FALSE),
  (12, 9, TRUE),
  (14, 9, FALSE),
  (9, 10, FALSE),
  (4, 13, FALSE),
  (6, 13, FALSE);

INSERT INTO baggage_allowances (flight_id, travel_class, cabin_bag_kg, checked_bag_kg, checked_bag_pieces, extra_bag_fee) VALUES
  (1, 'ECONOMY', 8, 23, 1, 60.00),
  (2, 'ECONOMY', 8, 23, 1, 60.00),
  (2, 'BUSINESS', 18, 32, 2, 0.00),
  (3, 'ECONOMY', 8, 0, 0, 50.00),
  (4, 'ECONOMY', 8, 0, 0, 50.00),
  (5, 'ECONOMY', 12, 0, 0, 45.00),
  (6, 'ECONOMY', 12, 0, 0, 45.00),
  (7, 'ECONOMY', 8, 30, 1, 70.00),
  (8, 'ECONOMY', 8, 0, 0, 40.00),
  (9, 'ECONOMY', 8, 0, 0, 40.00),
  (10, 'ECONOMY', 12, 23, 1, 55.00),
  (11, 'ECONOMY', 8, 23, 1, 60.00),
  (12, 'ECONOMY', 8, 23, 1, 45.00),
  (13, 'ECONOMY', 23, 23, 1, 65.00),
  (14, 'ECONOMY', 8, 15, 1, 35.00);

INSERT INTO users (user_id, email, password_hash, first_name, last_name, phone, date_of_birth, country_id, created_at) VALUES
  (1, 'olena.koval@example.com', '$2b$12$abcdefghijklmnopqrstuu1', 'Olena', 'Koval', '+380671112233', '1995-03-12', 1, '2026-01-10 10:00:00'),
  (2, 'andrii.melnyk@example.com', '$2b$12$abcdefghijklmnopqrstuu2', 'Andrii', 'Melnyk', '+380672223344', '1990-07-25', 1, '2026-02-03 18:20:00'),
  (3, 'iryna.shevchenko@example.com', '$2b$12$abcdefghijklmnopqrstuu3', 'Iryna', 'Shevchenko', '+380673334455', '1988-11-02', 1, '2026-02-14 09:45:00'),
  (4, 'piotr.nowak@example.com', '$2b$12$abcdefghijklmnopqrstuu4', 'Piotr', 'Nowak', '+48501234567', '1985-05-30', 2, '2026-03-01 12:00:00'),
  (5, 'taras.bondar@example.com', '$2b$12$abcdefghijklmnopqrstuu5', 'Taras', 'Bondar', '+380674445566', '1999-01-19', 1, '2026-04-22 21:10:00'),
  (6, 'anna.schmidt@example.com', '$2b$12$abcdefghijklmnopqrstuu6', 'Anna', 'Schmidt', '+4915112345678', '1993-09-08', 3, '2026-05-05 08:30:00'),
  (7, 'maksym.tkachenko@example.com', '$2b$12$abcdefghijklmnopqrstuu7', 'Maksym', 'Tkachenko', '+380675556677', '2001-12-01', 1, '2026-06-11 14:55:00'),
  (8, 'sophie.martin@example.com', '$2b$12$abcdefghijklmnopqrstuu8', 'Sophie', 'Martin', '+33612345678', '1997-04-16', 5, '2026-07-01 16:00:00'),
  (9, 'dmytro.lysenko@example.com', '$2b$12$abcdefghijklmnopqrstuu9', 'Dmytro', 'Lysenko', '+380676667788', '1998-02-27', 1, '2026-08-14 11:25:00'),
  (10, 'marta.kowalska@example.com', '$2b$12$abcdefghijklmnopqrstu10', 'Marta', 'Kowalska', '+48502345678', '1996-10-09', 2, '2026-08-30 19:40:00');

INSERT INTO passengers (passenger_id, user_id, first_name, last_name, date_of_birth, passport_number, nationality_country_id) VALUES
  (1, 1, 'Olena', 'Koval', '1995-03-12', 'FT123456', 1),
  (2, 1, 'Mykola', 'Koval', '1993-08-21', 'FT654321', 1),
  (3, 2, 'Andrii', 'Melnyk', '1990-07-25', 'FU111222', 1),
  (4, 3, 'Iryna', 'Shevchenko', '1988-11-02', 'FU333444', 1),
  (5, 4, 'Piotr', 'Nowak', '1985-05-30', 'EA1234567', 2),
  (6, 5, 'Taras', 'Bondar', '1999-01-19', 'FV555666', 1),
  (7, 5, 'Oksana', 'Bondar', '2000-06-05', 'FV777888', 1),
  (8, 6, 'Anna', 'Schmidt', '1993-09-08', 'C01X00T47', 3),
  (9, 7, 'Maksym', 'Tkachenko', '2001-12-01', 'FW999000', 1),
  (10, 8, 'Sophie', 'Martin', '1997-04-16', '19AB12345', 5),
  (11, 9, 'Dmytro', 'Lysenko', '1998-02-27', 'FX121314', 1),
  (12, 10, 'Marta', 'Kowalska', '1996-10-09', 'EB7654321', 2);

INSERT INTO bookings (booking_id, booking_reference, user_id, created_at, currency, status) VALUES
  (1, 'K7Q2LM', 1, '2026-09-01 19:15:00', 'EUR', 'CONFIRMED'),
  (2, 'P3XW9A', 2, '2026-09-03 11:02:00', 'EUR', 'CONFIRMED'),
  (3, 'Z8RT4C', 3, '2026-09-05 22:40:00', 'EUR', 'CONFIRMED'),
  (4, 'M2NB6D', 1, '2026-09-10 08:05:00', 'EUR', 'CONFIRMED'),
  (5, 'H5JK1E', 4, '2026-09-12 13:30:00', 'EUR', 'CONFIRMED'),
  (6, 'W9VF3G', 5, '2026-09-15 17:45:00', 'EUR', 'CONFIRMED'),
  (7, 'T4YU8H', 6, '2026-09-18 09:20:00', 'EUR', 'CONFIRMED'),
  (8, 'B6CD2K', 7, '2026-09-20 20:00:00', 'EUR', 'CANCELLED'),
  (9, 'R1LS5N', 9, '2026-09-25 10:10:00', 'EUR', 'PENDING'),
  (10, 'Q8MK2P', 10, '2026-09-26 15:50:00', 'EUR', 'PENDING');

INSERT INTO booking_segments (booking_id, segment_order, flight_id) VALUES
  (1, 1, 1),
  (1, 2, 2),
  (2, 1, 3),
  (2, 2, 4),
  (3, 1, 5),
  (3, 2, 6),
  (4, 1, 10),
  (5, 1, 8),
  (5, 2, 9),
  (6, 1, 11),
  (6, 2, 7),
  (7, 1, 2),
  (8, 1, 5),
  (9, 1, 12),
  (10, 1, 13);

INSERT INTO tickets (ticket_number, booking_id, flight_id, passenger_id, travel_class, seat_number, price) VALUES
  ('0802100000001', 1, 1, 1, 'ECONOMY', '3A', 89.00),
  ('0802100000002', 1, 1, 2, 'ECONOMY', '3C', 89.00),
  ('0802100000003', 1, 2, 1, 'ECONOMY', '14A', 149.00),
  ('0802100000004', 1, 2, 2, 'ECONOMY', '14B', 149.00),
  ('2202100000001', 2, 3, 3, 'ECONOMY', '8F', 120.00),
  ('2202100000002', 2, 4, 3, 'ECONOMY', '21C', 160.00),
  ('0742100000001', 3, 5, 4, 'ECONOMY', '5D', 110.00),
  ('0742100000002', 3, 6, 4, 'ECONOMY', '17A', 95.00),
  ('0572100000001', 4, 10, 1, 'ECONOMY', '10A', 135.00),
  ('2572100000001', 5, 8, 5, 'ECONOMY', '2C', 85.00),
  ('2572100000002', 5, 9, 5, 'ECONOMY', '11F', 130.00),
  ('0802100000005', 6, 11, 6, 'ECONOMY', '4A', 89.00),
  ('2352100000001', 6, 7, 6, 'ECONOMY', '27A', 140.00),
  ('0802100000006', 7, 2, 8, 'BUSINESS', '2A', 379.00),
  ('0742100000003', 8, 5, 9, 'ECONOMY', '12B', 110.00);

INSERT INTO payments (booking_id, amount, method, status, transaction_ref, paid_at) VALUES
  (1, 476.00, 'CARD', 'SUCCEEDED', 'TXN-20260901-0001', '2026-09-01 19:17:00'),
  (2, 280.00, 'APPLE_PAY', 'SUCCEEDED', 'TXN-20260903-0002', '2026-09-03 11:03:00'),
  (3, 205.00, 'GOOGLE_PAY', 'SUCCEEDED', 'TXN-20260905-0003', '2026-09-05 22:41:00'),
  (4, 135.00, 'CARD', 'SUCCEEDED', 'TXN-20260910-0004', '2026-09-10 08:06:00'),
  (5, 215.00, 'CARD', 'FAILED', 'TXN-20260912-0005', '2026-09-12 13:31:00'),
  (5, 215.00, 'PAYPAL', 'SUCCEEDED', 'TXN-20260912-0006', '2026-09-12 13:36:00'),
  (6, 229.00, 'CARD', 'SUCCEEDED', 'TXN-20260915-0007', '2026-09-15 17:47:00'),
  (7, 379.00, 'APPLE_PAY', 'SUCCEEDED', 'TXN-20260918-0008', '2026-09-18 09:21:00'),
  (8, 110.00, 'CARD', 'REFUNDED', 'TXN-20260920-0009', '2026-09-20 20:01:00'),
  (9, 95.00, 'CARD', 'PENDING', 'TXN-20260925-0010', '2026-09-25 10:12:00'),
  (10, 150.00, 'GOOGLE_PAY', 'PENDING', 'TXN-20260926-0011', '2026-09-26 15:52:00');
