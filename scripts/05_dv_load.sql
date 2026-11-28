-- =====================================================================
-- Первоначальная загрузка Data Vault из оперативной модели 3NF.
-- Порядок: хабы -> связи -> спутники. Все строки получают одну и ту же
-- дату загрузки load_dts и источник rec_src, что обеспечивает трассировку.
-- =====================================================================
SET search_path TO video_dv;

CREATE TEMP TABLE batch AS
SELECT TIMESTAMP '2026-03-10 09:00:00' AS load_dts,
       'video_3nf.initial'::VARCHAR(50) AS rec_src;

-- 1. Хабы: загружаем только уникальные бизнес-ключи
INSERT INTO hub_film (film_bk, load_dts, rec_src)
SELECT f.title || '|' || f.release_year, b.load_dts, b.rec_src
FROM video_3nf.film f CROSS JOIN batch b;

INSERT INTO hub_client (client_bk, load_dts, rec_src)
SELECT c.ticket_number, b.load_dts, b.rec_src
FROM video_3nf.client c CROSS JOIN batch b;

INSERT INTO hub_copy (copy_bk, load_dts, rec_src)
SELECT fc.inventory_number, b.load_dts, b.rec_src
FROM video_3nf.film_copy fc CROSS JOIN batch b;

INSERT INTO hub_genre (genre_bk, load_dts, rec_src)
SELECT g.genre_name, b.load_dts, b.rec_src
FROM video_3nf.genre g CROSS JOIN batch b;

-- 2. Связи: ключи хабов мигрируют в связи, ключи хабов НЕ мигрируют в хабы
INSERT INTO lnk_film_genre (film_sk, genre_sk, load_dts, rec_src)
SELECT hf.film_sk, hg.genre_sk, b.load_dts, b.rec_src
FROM video_3nf.film f
JOIN video_3nf.genre g ON g.genre_id = f.genre_id
JOIN hub_film hf ON hf.film_bk = f.title || '|' || f.release_year
JOIN hub_genre hg ON hg.genre_bk = g.genre_name
CROSS JOIN batch b;

INSERT INTO lnk_film_copy (film_sk, copy_sk, load_dts, rec_src)
SELECT hf.film_sk, hc.copy_sk, b.load_dts, b.rec_src
FROM video_3nf.film_copy fc
JOIN video_3nf.film f ON f.film_id = fc.film_id
JOIN hub_film hf ON hf.film_bk = f.title || '|' || f.release_year
JOIN hub_copy hc ON hc.copy_bk = fc.inventory_number
CROSS JOIN batch b;

INSERT INTO lnk_rental (rental_bk, client_sk, copy_sk, load_dts, rec_src)
SELECT r.receipt_no, hc.client_sk, hcp.copy_sk, b.load_dts, b.rec_src
FROM video_3nf.rental r
JOIN video_3nf.client c ON c.client_id = r.client_id
JOIN video_3nf.film_copy fc ON fc.copy_id = r.copy_id
JOIN hub_client hc ON hc.client_bk = c.ticket_number
JOIN hub_copy hcp ON hcp.copy_bk = fc.inventory_number
CROSS JOIN batch b;

-- 3. Спутники хабов
INSERT INTO sat_film_desc (film_sk, load_dts, title, release_year,
                           duration_min, age_rating, rec_src)
SELECT hf.film_sk, b.load_dts, f.title, f.release_year,
       f.duration_min, f.age_rating, b.rec_src
FROM video_3nf.film f
JOIN hub_film hf ON hf.film_bk = f.title || '|' || f.release_year
CROSS JOIN batch b;

INSERT INTO sat_film_price (film_sk, load_dts, daily_rate, rec_src)
SELECT hf.film_sk, b.load_dts, f.daily_rate, b.rec_src
FROM video_3nf.film f
JOIN hub_film hf ON hf.film_bk = f.title || '|' || f.release_year
CROSS JOIN batch b;

INSERT INTO sat_client_identity (client_sk, load_dts, full_name, birth_date, rec_src)
SELECT hc.client_sk, b.load_dts, c.full_name, c.birth_date, b.rec_src
FROM video_3nf.client c
JOIN hub_client hc ON hc.client_bk = c.ticket_number
CROSS JOIN batch b;

INSERT INTO sat_client_contact (client_sk, load_dts, phone, email, rec_src)
SELECT hc.client_sk, b.load_dts, c.phone, c.email, b.rec_src
FROM video_3nf.client c
JOIN hub_client hc ON hc.client_bk = c.ticket_number
CROSS JOIN batch b;

INSERT INTO sat_copy_static (copy_sk, load_dts, acquired_on, rec_src)
SELECT hc.copy_sk, b.load_dts, fc.acquired_on, b.rec_src
FROM video_3nf.film_copy fc
JOIN hub_copy hc ON hc.copy_bk = fc.inventory_number
CROSS JOIN batch b;

INSERT INTO sat_copy_status (copy_sk, load_dts, condition_status, rec_src)
SELECT hc.copy_sk, b.load_dts, fc.condition_status, b.rec_src
FROM video_3nf.film_copy fc
JOIN hub_copy hc ON hc.copy_bk = fc.inventory_number
CROSS JOIN batch b;

INSERT INTO sat_genre (genre_sk, load_dts, description, rec_src)
SELECT hg.genre_sk, b.load_dts, g.description, b.rec_src
FROM video_3nf.genre g
JOIN hub_genre hg ON hg.genre_bk = g.genre_name
CROSS JOIN batch b;

-- 4. Спутники связей
INSERT INTO sat_rental_facts (rental_sk, load_dts, issued_on, due_on,
                              rental_price, deposit, rec_src)
SELECT lr.rental_sk, b.load_dts, r.issued_on, r.due_on,
       r.rental_price, r.deposit, b.rec_src
FROM video_3nf.rental r
JOIN lnk_rental lr ON lr.rental_bk = r.receipt_no
CROSS JOIN batch b;

INSERT INTO sat_rental_status (rental_sk, load_dts, returned_on, status, rec_src)
SELECT lr.rental_sk, b.load_dts, r.returned_on,
       CASE WHEN r.returned_on IS NULL THEN 'issued' ELSE 'returned' END,
       b.rec_src
FROM video_3nf.rental r
JOIN lnk_rental lr ON lr.rental_bk = r.receipt_no
CROSS JOIN batch b;

-- ---------------------------------------------------------------------
-- Представления "текущей картинки": для каждого ключа берём строку
-- спутника с максимальной датой загрузки (стиль 1 дат из статьи).
-- ---------------------------------------------------------------------
CREATE VIEW v_film_current AS
SELECT h.film_sk, h.film_bk,
       d.title, d.release_year, d.duration_min, d.age_rating,
       p.daily_rate, GREATEST(d.load_dts, p.load_dts) AS last_load_dts
FROM hub_film h
JOIN LATERAL (SELECT * FROM sat_film_desc s
              WHERE s.film_sk = h.film_sk ORDER BY load_dts DESC LIMIT 1) d ON TRUE
JOIN LATERAL (SELECT * FROM sat_film_price s
              WHERE s.film_sk = h.film_sk ORDER BY load_dts DESC LIMIT 1) p ON TRUE;

CREATE VIEW v_client_current AS
SELECT h.client_sk, h.client_bk,
       i.full_name, i.birth_date, c.phone, c.email,
       GREATEST(i.load_dts, c.load_dts) AS last_load_dts
FROM hub_client h
JOIN LATERAL (SELECT * FROM sat_client_identity s
              WHERE s.client_sk = h.client_sk ORDER BY load_dts DESC LIMIT 1) i ON TRUE
JOIN LATERAL (SELECT * FROM sat_client_contact s
              WHERE s.client_sk = h.client_sk ORDER BY load_dts DESC LIMIT 1) c ON TRUE;

CREATE VIEW v_copy_current AS
SELECT h.copy_sk, h.copy_bk,
       s.acquired_on, st.condition_status,
       GREATEST(s.load_dts, st.load_dts) AS last_load_dts
FROM hub_copy h
JOIN LATERAL (SELECT * FROM sat_copy_static x
              WHERE x.copy_sk = h.copy_sk ORDER BY load_dts DESC LIMIT 1) s ON TRUE
JOIN LATERAL (SELECT * FROM sat_copy_status x
              WHERE x.copy_sk = h.copy_sk ORDER BY load_dts DESC LIMIT 1) st ON TRUE;

CREATE VIEW v_rental_current AS
SELECT l.rental_sk, l.rental_bk, l.client_sk, l.copy_sk,
       f.issued_on, f.due_on, f.rental_price, f.deposit,
       st.returned_on, st.status,
       GREATEST(f.load_dts, st.load_dts) AS last_load_dts
FROM lnk_rental l
JOIN LATERAL (SELECT * FROM sat_rental_facts s
              WHERE s.rental_sk = l.rental_sk ORDER BY load_dts DESC LIMIT 1) f ON TRUE
JOIN LATERAL (SELECT * FROM sat_rental_status s
              WHERE s.rental_sk = l.rental_sk ORDER BY load_dts DESC LIMIT 1) st ON TRUE;

CREATE VIEW v_rental_detail_dv AS
SELECT r.rental_bk, c.client_bk, c.full_name,
       f.title, f.release_year, hg.genre_bk AS genre_name,
       cp.copy_bk, r.issued_on, r.due_on, r.returned_on,
       r.rental_price, r.status
FROM v_rental_current r
JOIN v_client_current c ON c.client_sk = r.client_sk
JOIN v_copy_current   cp ON cp.copy_sk = r.copy_sk
JOIN lnk_film_copy lfc ON lfc.copy_sk = cp.copy_sk
JOIN v_film_current   f ON f.film_sk  = lfc.film_sk
JOIN lnk_film_genre lfg ON lfg.film_sk = f.film_sk
JOIN hub_genre hg ON hg.genre_sk = lfg.genre_sk;

COMMENT ON VIEW v_rental_detail_dv IS
    'Детализация проката из Data Vault: соединение хабов через связи и текущие спутники';

-- Сводка по загрузке
SELECT 'hub_film' AS object_name, count(*) AS rows_count FROM hub_film
UNION ALL SELECT 'hub_client',   count(*) FROM hub_client
UNION ALL SELECT 'hub_copy',     count(*) FROM hub_copy
UNION ALL SELECT 'hub_genre',    count(*) FROM hub_genre
UNION ALL SELECT 'lnk_film_genre',count(*) FROM lnk_film_genre
UNION ALL SELECT 'lnk_film_copy', count(*) FROM lnk_film_copy
UNION ALL SELECT 'lnk_rental',    count(*) FROM lnk_rental
UNION ALL SELECT 'sat_film_desc', count(*) FROM sat_film_desc
UNION ALL SELECT 'sat_film_price',count(*) FROM sat_film_price
UNION ALL SELECT 'sat_client_identity', count(*) FROM sat_client_identity
UNION ALL SELECT 'sat_client_contact',  count(*) FROM sat_client_contact
UNION ALL SELECT 'sat_copy_static',     count(*) FROM sat_copy_static
UNION ALL SELECT 'sat_copy_status',     count(*) FROM sat_copy_status
UNION ALL SELECT 'sat_genre',           count(*) FROM sat_genre
UNION ALL SELECT 'sat_rental_facts',    count(*) FROM sat_rental_facts
UNION ALL SELECT 'sat_rental_status',   count(*) FROM sat_rental_status
ORDER BY object_name;
