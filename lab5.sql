-- =====================================================================
-- Лабораторна робота №5. Stored programs in MySQL. Варіант 77: Skyscanner
-- Спершу виконайте data.sql (створення БД), потім цей файл:
--   mysql -u root -p < lab5.sql
-- Скрипт можна запускати повторно.
-- =====================================================================
USE skyscanner;

-- ---------------------------------------------------------------------
-- Очищення (щоб скрипт можна було запускати повторно)
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_airline_reviews_bi;
DROP TRIGGER IF EXISTS trg_airline_reviews_bu;
DROP TRIGGER IF EXISTS trg_airlines_bd_reviews;
DROP TRIGGER IF EXISTS trg_airlines_bu_reviews;
DROP TRIGGER IF EXISTS trg_countries_bd_forbid;
DROP TRIGGER IF EXISTS trg_users_bi_letter;
DROP TRIGGER IF EXISTS trg_users_bu_letter;
DROP TRIGGER IF EXISTS trg_flights_au_log;
DROP PROCEDURE IF EXISTS sp_insert_aircraft_model;
DROP PROCEDURE IF EXISTS sp_add_airline_base_airport;
DROP PROCEDURE IF EXISTS sp_insert_noname_batch;
DROP PROCEDURE IF EXISTS sp_flight_price_stat;
DROP PROCEDURE IF EXISTS sp_split_airlines_random;
DROP FUNCTION IF EXISTS fn_flight_price_stat;
DROP TABLE IF EXISTS airline_reviews;
DROP TABLE IF EXISTS flights_update_log;

-- =====================================================================
-- 1. Нова таблиця airline_reviews зі зв'язком 1:M до airlines
--    БЕЗ фізичного FOREIGN KEY. Цілісність забезпечують тригери.
-- =====================================================================
CREATE TABLE airline_reviews (
  review_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
  airline_id  INT UNSIGNED NOT NULL,              -- логічне посилання на airlines.airline_id
  author_name VARCHAR(100) NOT NULL,
  rating      TINYINT UNSIGNED NOT NULL,
  comment     VARCHAR(255) NULL,
  created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (review_id),
  INDEX idx_airline_reviews_airline (airline_id),
  CONSTRAINT chk_airline_reviews_rating CHECK (rating BETWEEN 1 AND 5)
) ENGINE = InnoDB;

-- Журнал змін рейсів (для тригера 3.3)
CREATE TABLE flights_update_log (
  log_id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
  flight_id     INT UNSIGNED NOT NULL,
  flight_number VARCHAR(8)   NOT NULL,
  old_status    VARCHAR(20)  NULL,
  new_status    VARCHAR(20)  NULL,
  old_price     DECIMAL(10,2) NULL,
  new_price     DECIMAL(10,2) NULL,
  changed_by    VARCHAR(100) NOT NULL,
  changed_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (log_id)
) ENGINE = InnoDB;

DELIMITER $$

-- ---------------------------------------------------------------------
-- 1. Тригери, що замінюють FOREIGN KEY airline_reviews.airline_id -> airlines.airline_id
-- ---------------------------------------------------------------------
-- (дочірня таблиця) не можна додати відгук на неіснуючу авіакомпанію
CREATE TRIGGER trg_airline_reviews_bi BEFORE INSERT ON airline_reviews
FOR EACH ROW
BEGIN
  IF NOT EXISTS (SELECT 1 FROM airlines WHERE airline_id = NEW.airline_id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Integrity error: airline_id does not exist in airlines';
  END IF;
END$$

-- (дочірня таблиця) не можна перенести відгук на неіснуючу авіакомпанію
CREATE TRIGGER trg_airline_reviews_bu BEFORE UPDATE ON airline_reviews
FOR EACH ROW
BEGIN
  IF NOT EXISTS (SELECT 1 FROM airlines WHERE airline_id = NEW.airline_id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Integrity error: airline_id does not exist in airlines';
  END IF;
END$$

-- (батьківська таблиця) не можна видалити авіакомпанію, у якої є відгуки (RESTRICT)
CREATE TRIGGER trg_airlines_bd_reviews BEFORE DELETE ON airlines
FOR EACH ROW
BEGIN
  IF EXISTS (SELECT 1 FROM airline_reviews WHERE airline_id = OLD.airline_id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Integrity error: airline has reviews and cannot be deleted';
  END IF;
END$$

-- (батьківська таблиця) не можна змінити airline_id авіакомпанії, у якої є відгуки
CREATE TRIGGER trg_airlines_bu_reviews BEFORE UPDATE ON airlines
FOR EACH ROW
BEGIN
  IF NEW.airline_id <> OLD.airline_id
     AND EXISTS (SELECT 1 FROM airline_reviews WHERE airline_id = OLD.airline_id) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Integrity error: airline has reviews, airline_id cannot be changed';
  END IF;
END$$

DELIMITER ;

-- Тестові відгуки (тригери вже перевіряють airline_id)
INSERT INTO airline_reviews (airline_id, author_name, rating, comment) VALUES
  (1, 'Olena Koval',      5, 'Comfortable flight from Rzeszow to Warsaw'),
  (1, 'Taras Bondar',     4, 'Good connection in Warsaw'),
  (2, 'Andrii Melnyk',    3, 'Flight was delayed for 40 minutes'),
  (3, 'Iryna Shevchenko', 5, 'Friendly crew'),
  (5, 'Piotr Nowak',      4, 'Short and smooth flight'),
  (10, 'Sophie Martin',   5, 'Great service in economy');

DELIMITER $$

-- =====================================================================
-- 3. Три довільні тригери
-- =====================================================================
-- 3.1  Заборонити видалення рядків з таблиці countries (довідник країн)
CREATE TRIGGER trg_countries_bd_forbid BEFORE DELETE ON countries
FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000'
    SET MESSAGE_TEXT = 'Deleting rows from countries is forbidden';
END$$

-- 3.2  Перша літера email має збігатися з першою літерою сусіднього поля first_name
CREATE TRIGGER trg_users_bi_letter BEFORE INSERT ON users
FOR EACH ROW
BEGIN
  IF LOWER(LEFT(NEW.email, 1)) <> LOWER(LEFT(NEW.first_name, 1)) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'First letter of email must match first letter of first_name';
  END IF;
END$$

CREATE TRIGGER trg_users_bu_letter BEFORE UPDATE ON users
FOR EACH ROW
BEGIN
  IF LOWER(LEFT(NEW.email, 1)) <> LOWER(LEFT(NEW.first_name, 1)) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'First letter of email must match first letter of first_name';
  END IF;
END$$

-- 3.3  Журнал зі штампом часу при модифікації даних у flights
--      (записується, коли змінюється статус або ціна рейсу)
CREATE TRIGGER trg_flights_au_log AFTER UPDATE ON flights
FOR EACH ROW
BEGIN
  IF NOT (OLD.status <=> NEW.status) OR NOT (OLD.base_price <=> NEW.base_price) THEN
    INSERT INTO flights_update_log
      (flight_id, flight_number, old_status, new_status, old_price, new_price, changed_by)
    VALUES
      (NEW.flight_id, NEW.flight_number, OLD.status, NEW.status, OLD.base_price, NEW.base_price, CURRENT_USER());
  END IF;
END$$

-- =====================================================================
-- 2.a  Параметризована вставка у таблицю aircraft_models
-- =====================================================================
CREATE PROCEDURE sp_insert_aircraft_model(
  IN p_manufacturer  VARCHAR(100),
  IN p_model_name    VARCHAR(100),
  IN p_seat_capacity INT)
BEGIN
  IF p_manufacturer IS NULL OR TRIM(p_manufacturer) = ''
     OR p_model_name IS NULL OR TRIM(p_model_name) = '' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Manufacturer and model name must not be empty';
  END IF;
  IF p_seat_capacity IS NULL OR p_seat_capacity <= 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Seat capacity must be positive';
  END IF;

  INSERT INTO aircraft_models (manufacturer, model_name, seat_capacity)
  VALUES (TRIM(p_manufacturer), TRIM(p_model_name), p_seat_capacity);

  SELECT * FROM aircraft_models WHERE aircraft_model_id = LAST_INSERT_ID();
END$$

-- =====================================================================
-- 2.b  Зв'язок M:M: вставка в airline_base_airports за реальними значеннями
--      (назва авіакомпанії + назва аеропорту), а не за id
-- =====================================================================
CREATE PROCEDURE sp_add_airline_base_airport(
  IN p_airline_name VARCHAR(150),
  IN p_airport_name VARCHAR(150),
  IN p_is_hub       BOOLEAN,
  IN p_since_date   DATE)
BEGIN
  DECLARE v_airline_id INT UNSIGNED DEFAULT NULL;
  DECLARE v_airport_id INT UNSIGNED DEFAULT NULL;

  SELECT airline_id INTO v_airline_id FROM airlines
   WHERE name = p_airline_name ORDER BY airline_id LIMIT 1;
  SELECT airport_id INTO v_airport_id FROM airports
   WHERE name = p_airport_name ORDER BY airport_id LIMIT 1;

  IF v_airline_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Airline with this name not found';
  END IF;
  IF v_airport_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Airport with this name not found';
  END IF;

  INSERT INTO airline_base_airports (airline_id, airport_id, is_hub, since_date)
  VALUES (v_airline_id, v_airport_id, IFNULL(p_is_hub, FALSE), p_since_date)
  ON DUPLICATE KEY UPDATE is_hub = IFNULL(p_is_hub, FALSE), since_date = p_since_date;

  SELECT al.airline_id, al.name AS airline, ap.airport_id, ap.name AS airport,
         ap.iata_code, aba.is_hub, aba.since_date
    FROM airline_base_airports aba
    JOIN airlines al ON al.airline_id = aba.airline_id
    JOIN airports ap ON ap.airport_id = aba.airport_id
   WHERE aba.airline_id = v_airline_id AND aba.airport_id = v_airport_id;
END$$

-- =====================================================================
-- 2.c  Пакет: вставка 10 рядків у aircraft_models у форматі Noname<№>
--      Нумерація продовжується з найбільшого вже існуючого номера.
-- =====================================================================
CREATE PROCEDURE sp_insert_noname_batch()
BEGIN
  DECLARE v_i INT DEFAULT 1;
  DECLARE v_start INT DEFAULT 0;
  DECLARE v_prev_max INT DEFAULT 0;

  SELECT IFNULL(MAX(aircraft_model_id), 0) INTO v_prev_max FROM aircraft_models;
  SELECT IFNULL(MAX(CAST(SUBSTRING(model_name, 7) AS UNSIGNED)), 0) INTO v_start
    FROM aircraft_models WHERE model_name REGEXP '^Noname[0-9]+$';

  START TRANSACTION;
  WHILE v_i <= 10 DO
    INSERT INTO aircraft_models (manufacturer, model_name, seat_capacity)
    VALUES ('Noname', CONCAT('Noname', v_start + v_i), 100);
    SET v_i = v_i + 1;
  END WHILE;
  COMMIT;

  SELECT aircraft_model_id, manufacturer, model_name, seat_capacity
    FROM aircraft_models WHERE aircraft_model_id > v_prev_max ORDER BY aircraft_model_id;
END$$

-- =====================================================================
-- 2.d  Користувацька функція: Max / Min / Sum / Avg для flights.base_price
--      і процедура, яка викликає її у SELECT
-- =====================================================================
CREATE FUNCTION fn_flight_price_stat(p_stat VARCHAR(10))
RETURNS DECIMAL(12,2)
READS SQL DATA
BEGIN
  DECLARE v DECIMAL(12,2) DEFAULT NULL;
  CASE UPPER(p_stat)
    WHEN 'MAX' THEN SELECT MAX(base_price) INTO v FROM flights;
    WHEN 'MIN' THEN SELECT MIN(base_price) INTO v FROM flights;
    WHEN 'SUM' THEN SELECT SUM(base_price) INTO v FROM flights;
    WHEN 'AVG' THEN SELECT AVG(base_price) INTO v FROM flights;
    ELSE SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stat must be MAX, MIN, SUM or AVG';
  END CASE;
  RETURN v;
END$$

CREATE PROCEDURE sp_flight_price_stat(IN p_stat VARCHAR(10))
BEGIN
  SELECT UPPER(p_stat) AS stat,
         'flights.base_price' AS column_name,
         fn_flight_price_stat(p_stat) AS value;
END$$

-- =====================================================================
-- 2.e (i)  Курсор: динамічно створити 2 таблиці з штампом часу в імені
--          (структура = airlines) і випадково розкидати рядки airlines
--          між ними. Кожен запуск створює нову пару таблиць.
-- =====================================================================
CREATE PROCEDURE sp_split_airlines_random()
BEGIN
  DECLARE v_id INT UNSIGNED;
  DECLARE v_done INT DEFAULT 0;
  DECLARE v_c1 INT DEFAULT 0;
  DECLARE v_c2 INT DEFAULT 0;
  DECLARE cur CURSOR FOR SELECT airline_id FROM airlines ORDER BY airline_id;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = 1;

  SET @stamp = DATE_FORMAT(NOW(6), '%Y%m%d_%H%i%S_%f');
  SET @t1 = CONCAT('airlines_', @stamp, '_1');
  SET @t2 = CONCAT('airlines_', @stamp, '_2');

  SET @sql = CONCAT('CREATE TABLE `', @t1, '` LIKE airlines');
  PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
  SET @sql = CONCAT('CREATE TABLE `', @t2, '` LIKE airlines');
  PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

  SET @sql = CONCAT('INSERT INTO `', @t1, '` SELECT * FROM airlines WHERE airline_id = ?');
  PREPARE ins1 FROM @sql;
  SET @sql = CONCAT('INSERT INTO `', @t2, '` SELECT * FROM airlines WHERE airline_id = ?');
  PREPARE ins2 FROM @sql;

  OPEN cur;
  read_loop: LOOP
    FETCH cur INTO v_id;
    IF v_done = 1 THEN
      LEAVE read_loop;
    END IF;
    SET @id = v_id;
    IF RAND() < 0.5 THEN
      EXECUTE ins1 USING @id;
      SET v_c1 = v_c1 + 1;
    ELSE
      EXECUTE ins2 USING @id;
      SET v_c2 = v_c2 + 1;
    END IF;
  END LOOP;
  CLOSE cur;

  DEALLOCATE PREPARE ins1;
  DEALLOCATE PREPARE ins2;

  SELECT @t1 AS table_1, v_c1 AS rows_1, @t2 AS table_2, v_c2 AS rows_2, v_c1 + v_c2 AS total;
END$$

DELIMITER ;
