-- =====================================================================
-- Демонстрация главного различия моделей: изменение атрибутов.
-- В 3NF UPDATE перезаписывает старое значение — история теряется.
-- В Data Vault вставляется НОВАЯ строка спутника с другой load_dts,
-- поэтому сохраняются все состояния объекта.
-- =====================================================================
SET search_path TO video_dv;

-- 1. Изменения в источнике (оперативная модель 3NF)
UPDATE video_3nf.client
   SET phone = '+7 916 999-00-01'
 WHERE ticket_number = 'AB-1001';

UPDATE video_3nf.film
   SET daily_rate = 130.00
 WHERE title = 'Побег из Шоушенка';

UPDATE video_3nf.film_copy
   SET condition_status = 'good'
 WHERE inventory_number = 'INV-0002';

UPDATE video_3nf.rental
   SET returned_on = DATE '2026-03-11'
 WHERE receipt_no = 'R-0012';

-- 2. Дельта-загрузка в спутники Data Vault
CREATE TEMP TABLE delta AS
SELECT TIMESTAMP '2026-03-12 11:30:00' AS load_dts,
       'video_3nf.delta'::VARCHAR(50) AS rec_src;

INSERT INTO sat_client_contact (client_sk, load_dts, phone, email, rec_src)
SELECT hc.client_sk, d.load_dts, c.phone, c.email, d.rec_src
FROM video_3nf.client c
JOIN hub_client hc ON hc.client_bk = c.ticket_number
CROSS JOIN delta d
WHERE c.ticket_number = 'AB-1001';

INSERT INTO sat_film_price (film_sk, load_dts, daily_rate, rec_src)
SELECT hf.film_sk, d.load_dts, f.daily_rate, d.rec_src
FROM video_3nf.film f
JOIN hub_film hf ON hf.film_bk = f.title || '|' || f.release_year
CROSS JOIN delta d
WHERE f.title = 'Побег из Шоушенка';

INSERT INTO sat_copy_status (copy_sk, load_dts, condition_status, rec_src)
SELECT hc.copy_sk, d.load_dts, fc.condition_status, d.rec_src
FROM video_3nf.film_copy fc
JOIN hub_copy hc ON hc.copy_bk = fc.inventory_number
CROSS JOIN delta d
WHERE fc.inventory_number = 'INV-0002';

INSERT INTO sat_rental_status (rental_sk, load_dts, returned_on, status, rec_src)
SELECT lr.rental_sk, d.load_dts, r.returned_on, 'returned', d.rec_src
FROM video_3nf.rental r
JOIN lnk_rental lr ON lr.rental_bk = r.receipt_no
CROSS JOIN delta d
WHERE r.receipt_no = 'R-0012';

-- 3. Проверка: в 3NF осталась только одна (новая) версия значения
SELECT '3NF: телефон клиента AB-1001' AS check_name,
       ticket_number AS object_key, phone AS value_now,
       1 AS history_rows
FROM video_3nf.client WHERE ticket_number = 'AB-1001';

-- 4. Проверка: в Data Vault хранятся обе версии значения
SELECT 'DV: история телефона AB-1001' AS check_name,
       h.client_bk AS object_key, s.phone AS value_now,
       s.load_dts, s.rec_src
FROM sat_client_contact s
JOIN hub_client h ON h.client_sk = s.client_sk
WHERE h.client_bk = 'AB-1001'
ORDER BY s.load_dts;

SELECT 'DV: история тарифа' AS check_name,
       f.title AS object_key, p.daily_rate, p.load_dts, p.rec_src
FROM sat_film_price p
JOIN v_film_current f ON f.film_sk = p.film_sk
WHERE f.title = 'Побег из Шоушенка'
ORDER BY p.load_dts;

SELECT 'DV: история состояния копии' AS check_name,
       c.copy_bk AS object_key, s.condition_status, s.load_dts
FROM sat_copy_status s
JOIN hub_copy c ON c.copy_sk = s.copy_sk
WHERE c.copy_bk = 'INV-0002'
ORDER BY s.load_dts;

SELECT 'DV: история статуса проката' AS check_name,
       r.rental_bk AS object_key, s.status,
       s.returned_on, s.load_dts
FROM sat_rental_status s
JOIN lnk_rental r ON r.rental_sk = s.rental_sk
WHERE r.rental_bk = 'R-0012'
ORDER BY s.load_dts;

-- 5. Текущие значения после дельты (все views автоматически берут последнюю строку)
SELECT client_bk, full_name, phone, email, last_load_dts
FROM v_client_current WHERE client_bk = 'AB-1001';

SELECT title, daily_rate FROM v_film_current WHERE title = 'Побег из Шоушенка';
SELECT copy_bk, condition_status FROM v_copy_current WHERE copy_bk = 'INV-0002';
SELECT rental_bk, status, returned_on FROM v_rental_current WHERE rental_bk = 'R-0012';
