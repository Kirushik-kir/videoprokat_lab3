#!/bin/zsh
# Воспроизведение всех экспериментов лабораторной работы № 7.
# Требуется локальный сервер PostgreSQL на порту 55432 (см. README).
set -e
BASE="${0:A:h:h}"
PGBIN=/opt/homebrew/opt/postgresql@16/bin
PSQL="$PGBIN/psql -h /tmp -p 55432 -U postgres -d videolab -v ON_ERROR_STOP=1"
cd "$BASE"

run() {  # <скрипт> <файл лога>
  echo "== $1 -> output/$2"
  eval "$PSQL -f scripts/$1" > "output/$2" 2>&1
}

run 01_3nf_schema.sql 01_3nf_schema.log
run 02_3nf_data.sql   02_3nf_data.log
run 03_3nf_queries.sql 03_3nf_queries_before.log
run 04_dv_schema.sql  04_dv_schema.log
run 05_dv_load.sql    05_dv_load.log
run 07_dv_queries.sql 07_dv_queries_before.log
run 08_compare.sql    08_compare_before.log
run 06_dv_delta.sql   06_dv_delta.log
run 03_3nf_queries.sql 03_3nf_queries_after.log
run 07_dv_queries.sql 07_dv_queries_after.log
run 08_compare.sql    08_compare_after.log

echo "Готово. Логи находятся в каталоге output."
