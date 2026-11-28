-- =====================================================================
-- Контрольные запросы к модели 3NF. Те же самые показатели будут
-- получены из модели Data Vault (см. 07_dv_queries.sql) и сравнены.
-- =====================================================================
SET search_path TO video_3nf;
\pset null '(NULL)'

-- Q1. Выручка и число прокатов по жанрам
SELECT g.genre_name,
       COUNT(*) AS rentals,
       SUM(r.rental_price) AS revenue
FROM rental r
JOIN film_copy fc ON fc.copy_id = r.copy_id
JOIN film f      ON f.film_id  = fc.film_id
JOIN genre g     ON g.genre_id = f.genre_id
GROUP BY g.genre_name
ORDER BY revenue DESC;

-- Q2. Три клиента с наибольшим числом прокатов
SELECT c.ticket_number, c.full_name,
       COUNT(*) AS rentals,
       SUM(r.rental_price) AS spent
FROM rental r
JOIN client c ON c.client_id = r.client_id
GROUP BY c.ticket_number, c.full_name
ORDER BY rentals DESC, spent DESC, c.ticket_number
LIMIT 3;

-- Q3. Просроченные прокаты на отчётную дату
SELECT receipt_no, ticket_number, full_name, title, due_on
FROM v_rental_detail
WHERE returned_on IS NULL AND due_on < DATE '2026-03-10'
ORDER BY due_on, receipt_no;

-- Q4. Средняя продолжительность проката по фильмам (только возвращённые)
SELECT f.title,
       COUNT(*) AS rentals,
       ROUND(AVG(r.returned_on - r.issued_on), 2) AS avg_days
FROM rental r
JOIN film_copy fc ON fc.copy_id = r.copy_id
JOIN film f       ON f.film_id  = fc.film_id
WHERE r.returned_on IS NOT NULL
GROUP BY f.title
ORDER BY avg_days DESC, f.title;

-- Q5. Текущее состояние клиента (в 3NF история изменений не хранится)
SELECT ticket_number, full_name, phone, email
FROM client
WHERE ticket_number = 'AB-1001';
