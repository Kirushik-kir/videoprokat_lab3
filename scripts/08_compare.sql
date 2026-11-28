-- =====================================================================
-- Автоматическая сверка результатов 3NF и Data Vault.
-- Для каждого запроса строятся два набора строк и вычисляется их
-- симметрическая разность (EXCEPT в обе стороны). Нулевое значение
-- differences означает полное совпадение.
-- =====================================================================
\pset null '(NULL)'

-- Q1: выручка по жанрам
CREATE TEMP TABLE q1a AS
SELECT g.genre_name, COUNT(*) AS rentals, SUM(r.rental_price) AS revenue
FROM video_3nf.rental r
JOIN video_3nf.film_copy fc ON fc.copy_id = r.copy_id
JOIN video_3nf.film f ON f.film_id = fc.film_id
JOIN video_3nf.genre g ON g.genre_id = f.genre_id
GROUP BY g.genre_name;

CREATE TEMP TABLE q1b AS
SELECT genre_name, COUNT(*) AS rentals, SUM(rental_price) AS revenue
FROM video_dv.v_rental_detail_dv
GROUP BY genre_name;

SELECT 'Q1 выручка по жанрам' AS test,
       (SELECT count(*) FROM (
          (SELECT * FROM q1a EXCEPT SELECT * FROM q1b)
          UNION ALL
          (SELECT * FROM q1b EXCEPT SELECT * FROM q1a)
        ) diff) AS differences;

-- Q2: топ-3 клиентов
CREATE TEMP TABLE q2a AS
SELECT c.ticket_number, c.full_name,
       COUNT(*) AS rentals, SUM(r.rental_price) AS spent
FROM video_3nf.rental r
JOIN video_3nf.client c ON c.client_id = r.client_id
GROUP BY c.ticket_number, c.full_name
ORDER BY rentals DESC, spent DESC, c.ticket_number LIMIT 3;

CREATE TEMP TABLE q2b AS
SELECT c.client_bk, c.full_name,
       COUNT(*) AS rentals, SUM(r.rental_price) AS spent
FROM video_dv.v_rental_current r
JOIN video_dv.v_client_current c ON c.client_sk = r.client_sk
GROUP BY c.client_bk, c.full_name
ORDER BY rentals DESC, spent DESC, c.client_bk LIMIT 3;

SELECT 'Q2 топ-3 клиентов' AS test,
       (SELECT count(*) FROM (
          (SELECT * FROM q2a EXCEPT SELECT * FROM q2b)
          UNION ALL
          (SELECT * FROM q2b EXCEPT SELECT * FROM q2a)
        ) diff) AS differences;

-- Q3: просроченные прокаты
CREATE TEMP TABLE q3a AS
SELECT r.receipt_no, c.ticket_number, c.full_name, f.title, r.due_on
FROM video_3nf.v_rental_detail v
JOIN video_3nf.rental r ON r.receipt_no = v.receipt_no
JOIN video_3nf.client c ON c.ticket_number = v.ticket_number
JOIN video_3nf.film f ON f.title = v.title
WHERE v.returned_on IS NULL AND v.due_on < DATE '2026-03-10';

CREATE TEMP TABLE q3b AS
SELECT rental_bk, client_bk, full_name, title, due_on
FROM video_dv.v_rental_detail_dv
WHERE status = 'issued' AND due_on < DATE '2026-03-10';

SELECT 'Q3 просроченные прокаты' AS test,
       (SELECT count(*) FROM (
          (SELECT * FROM q3a EXCEPT SELECT * FROM q3b)
          UNION ALL
          (SELECT * FROM q3b EXCEPT SELECT * FROM q3a)
        ) diff) AS differences;

-- Q4: средняя продолжительность проката
CREATE TEMP TABLE q4a AS
SELECT f.title, COUNT(*) AS rentals,
       ROUND(AVG(r.returned_on - r.issued_on), 2) AS avg_days
FROM video_3nf.rental r
JOIN video_3nf.film_copy fc ON fc.copy_id = r.copy_id
JOIN video_3nf.film f ON f.film_id = fc.film_id
WHERE r.returned_on IS NOT NULL
GROUP BY f.title;

CREATE TEMP TABLE q4b AS
SELECT title, COUNT(*) AS rentals,
       ROUND(AVG(returned_on - issued_on), 2) AS avg_days
FROM video_dv.v_rental_detail_dv
WHERE returned_on IS NOT NULL
GROUP BY title;

SELECT 'Q4 средний срок проката' AS test,
       (SELECT count(*) FROM (
          (SELECT * FROM q4a EXCEPT SELECT * FROM q4b)
          UNION ALL
          (SELECT * FROM q4b EXCEPT SELECT * FROM q4a)
        ) diff) AS differences;

-- Итоговая проверка Count таблиц
SELECT '3NF: число таблиц' AS test, count(*)::text AS value
FROM information_schema.tables
WHERE table_schema = 'video_3nf' AND table_type = 'BASE TABLE'
UNION ALL
SELECT 'DV: число таблиц', count(*)::text
FROM information_schema.tables
WHERE table_schema = 'video_dv' AND table_type = 'BASE TABLE';
