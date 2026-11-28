-- =====================================================================
-- Тестовые данные для модели 3NF (вариант 14 — видеопрокат)
-- Объём небольшой, но достаточный для демонстрации запросов и сравнения моделей.
-- =====================================================================
SET search_path TO video_3nf;

INSERT INTO genre (genre_name, description) VALUES
    ('драма',     'Психологические и бытовые истории'),
    ('комедия',   'Юмористические фильмы'),
    ('фантастика','Фантастические и научные сюжеты');

INSERT INTO film (title, release_year, genre_id, age_rating, duration_min, daily_rate) VALUES
    ('Побег из Шоушенка', 1994, 1, '16+', 142, 120.00),
    ('Операция Ы',        1965, 2, '6+',  94,  90.00),
    ('Назад в будущее',   1985, 3, '12+', 116, 150.00),
    ('Криминальное чтиво',1994, 1, '18+', 154, 140.00),
    ('Гагарин: Первый в космосе', 2019, 3, '12+', 108, 180.00);

INSERT INTO client (ticket_number, full_name, birth_date, phone, email, registered_on) VALUES
    ('AB-1001', 'Иванов Иван Иванович',   DATE '1988-04-12', '+7 916 100-10-01', 'ivanov@example.com',   DATE '2025-01-15'),
    ('AB-1002', 'Петров Пётр Петрович',   DATE '1992-09-03', '+7 916 100-10-02', 'petrov@example.com',   DATE '2025-02-20'),
    ('AB-1003', 'Сидорова Анна Сергеевна',DATE '1995-11-21', '+7 916 100-10-03', 'sidorova@example.com', DATE '2025-03-05'),
    ('AB-1004', 'Кузнецов Михаил Юрьевич',DATE '1980-01-30', '+7 916 100-10-04', 'kuznetsov@example.com',DATE '2025-04-11'),
    ('AB-1005', 'Орлова Мария Дмитриевна',DATE '2000-07-14', '+7 916 100-10-05', 'orlova@example.com',   DATE '2025-05-02'),
    ('AB-1006', 'Васильев Сергей Павлович',DATE '1975-06-08', '+7 916 100-10-06', 'vasilev@example.com',  DATE '2025-06-18');

INSERT INTO film_copy (inventory_number, film_id, acquired_on, condition_status) VALUES
    ('INV-0001', 1, DATE '2025-01-20', 'good'),
    ('INV-0002', 1, DATE '2025-01-20', 'fair'),
    ('INV-0003', 2, DATE '2025-02-25', 'good'),
    ('INV-0004', 3, DATE '2025-03-10', 'good'),
    ('INV-0005', 3, DATE '2025-03-10', 'good'),
    ('INV-0006', 4, DATE '2025-04-15', 'fair'),
    ('INV-0007', 5, DATE '2025-06-01', 'good'),
    ('INV-0008', 5, DATE '2025-06-01', 'good');

INSERT INTO rental (receipt_no, copy_id, client_id, issued_on, due_on, returned_on, rental_price, deposit) VALUES
    ('R-0001', 1, 1, DATE '2026-01-05', DATE '2026-01-07', DATE '2026-01-07', 240.00, 500.00),
    ('R-0002', 3, 2, DATE '2026-01-08', DATE '2026-01-10', DATE '2026-01-09', 180.00, 300.00),
    ('R-0003', 4, 3, DATE '2026-01-12', DATE '2026-01-14', DATE '2026-01-14', 300.00, 500.00),
    ('R-0004', 1, 4, DATE '2026-01-15', DATE '2026-01-17', DATE '2026-01-18', 240.00, 500.00),
    ('R-0005', 6, 5, DATE '2026-01-20', DATE '2026-01-22', DATE '2026-01-22', 280.00, 500.00),
    ('R-0006', 7, 1, DATE '2026-02-01', DATE '2026-02-03', DATE '2026-02-03', 360.00, 700.00),
    ('R-0007', 2, 2, DATE '2026-02-04', DATE '2026-02-06', DATE '2026-02-05', 180.00, 300.00),
    ('R-0008', 5, 3, DATE '2026-02-10', DATE '2026-02-12', DATE '2026-02-12', 300.00, 500.00),
    ('R-0009', 8, 4, DATE '2026-02-14', DATE '2026-02-16', DATE '2026-02-16', 360.00, 700.00),
    ('R-0010', 3, 5, DATE '2026-02-18', DATE '2026-02-20', DATE '2026-02-21', 180.00, 300.00),
    ('R-0011', 4, 6, DATE '2026-03-02', DATE '2026-03-04', DATE '2026-03-04', 300.00, 500.00),
    ('R-0012', 1, 3, DATE '2026-03-06', DATE '2026-03-08', NULL,          240.00, 500.00);

-- Вспомогательное представление: полная картина проката
CREATE OR REPLACE VIEW v_rental_detail AS
SELECT r.receipt_no, c.ticket_number, c.full_name,
       f.title, f.release_year, g.genre_name,
       fc.inventory_number, r.issued_on, r.due_on, r.returned_on, r.rental_price
FROM rental r
JOIN client     c  ON c.client_id   = r.client_id
JOIN film_copy  fc ON fc.copy_id    = r.copy_id
JOIN film       f  ON f.film_id     = fc.film_id
JOIN genre      g  ON g.genre_id    = f.genre_id;

COMMENT ON VIEW v_rental_detail IS 'Детализированный отчёт по прокату: соединение всех таблиц 3NF';

-- Сводка по загрузке
SELECT 'genre' AS table_name, count(*) AS rows_count FROM genre
UNION ALL SELECT 'film',     count(*) FROM film
UNION ALL SELECT 'client',   count(*) FROM client
UNION ALL SELECT 'film_copy',count(*) FROM film_copy
UNION ALL SELECT 'rental',   count(*) FROM rental
ORDER BY table_name;
