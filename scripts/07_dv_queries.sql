-- =====================================================================
-- Те же контрольные запросы к Data Vault. Показатели должны совпасть
-- с результатами 03_3nf_queries.sql (проверка — 08_compare.sql).
-- =====================================================================
SET search_path TO video_dv;
\pset null '(NULL)'

-- Q1. Выручка и число прокатов по жанрам
SELECT genre_name,
       COUNT(*) AS rentals,
       SUM(rental_price) AS revenue
FROM v_rental_detail_dv
GROUP BY genre_name
ORDER BY revenue DESC;

-- Q2. Три клиента с наибольшим числом прокатов
SELECT c.client_bk, c.full_name,
       COUNT(*) AS rentals,
       SUM(r.rental_price) AS spent
FROM v_rental_current r
JOIN v_client_current c ON c.client_sk = r.client_sk
GROUP BY c.client_bk, c.full_name
ORDER BY rentals DESC, spent DESC, c.client_bk
LIMIT 3;

-- Q3. Просроченные прокаты на отчётную дату
SELECT rental_bk, client_bk, full_name, title, due_on
FROM v_rental_detail_dv
WHERE status = 'issued' AND due_on < DATE '2026-03-10'
ORDER BY due_on, rental_bk;

-- Q4. Средняя продолжительность проката по фильмам
SELECT title,
       COUNT(*) AS rentals,
       ROUND(AVG(returned_on - issued_on), 2) AS avg_days
FROM v_rental_detail_dv
WHERE returned_on IS NOT NULL
GROUP BY title
ORDER BY avg_days DESC, title;

-- Q5. Текущее состояние клиента и его история (в 3NF доступно только текущее)
SELECT client_bk, full_name, phone, email, last_load_dts
FROM v_client_current WHERE client_bk = 'AB-1001';

SELECT h.client_bk, s.phone, s.load_dts, s.rec_src
FROM sat_client_contact s
JOIN hub_client h ON h.client_sk = s.client_sk
WHERE h.client_bk = 'AB-1001'
ORDER BY s.load_dts;
