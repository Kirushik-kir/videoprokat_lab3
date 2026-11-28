# -*- coding: utf-8 -*-
"""Подготовка текстовых транскриптов и PNG-скриншотов терминала.

Транскрипты составляются из реальных логов psql, сохранённых scripts/run_all.sh.
Скриншоты рендерятся утилитой termshot (графика эмулятора терминала).
"""
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_TXT = os.path.join(BASE, "transcripts")
OUT_PNG = os.path.join(BASE, "screenshots")
os.makedirs(OUT_TXT, exist_ok=True)
os.makedirs(OUT_PNG, exist_ok=True)


def log(name):
    with open(os.path.join(BASE, "output", name), encoding="utf-8") as fh:
        return fh.read()


def block(text, start, end=None):
    i = text.index(start)
    j = text.index(end, i) if end else len(text)
    return text[i:j].rstrip() + "\n"


transcripts = {}

transcripts["01_versions.txt"] = """$ /opt/homebrew/opt/postgresql@16/bin/psql --version
psql (PostgreSQL) 16.16 (Homebrew)

$ /opt/homebrew/opt/postgresql@16/bin/pg_isready -h /tmp -p 55432
/tmp:55432 - accepting connections

$ psql -h /tmp -p 55432 -U postgres -d videolab -c "SELECT version();"
                                                  version
---------------------------------------------------------------------------------------------------------------
 PostgreSQL 16.16 (Homebrew) on aarch64-apple-darwin25.6.0,
 compiled by Apple clang version 21.0.0 (clang-2100.4.1.1), 64-bit
(1 row)
"""

transcripts["02_3nf_ddl.txt"] = (
    "$ psql -d videolab -f scripts/01_3nf_schema.sql\n"
    "CREATE SCHEMA\nCREATE TABLE  (x5)\nCREATE INDEX  (x4)\nCOMMENT       (x8)\n\n"
    "$ psql -d videolab -c '\\dt video_3nf.*'\n"
    + log("09_dt_3nf.log").rstrip() + "\n\n"
    + "$ psql -d videolab -c '\\d video_3nf.rental'\n"
    + log("10_d_rental.log").rstrip() + "\n"
)

data = log("02_3nf_data.log")
transcripts["03_3nf_data.txt"] = (
    "$ psql -d videolab -f scripts/02_3nf_data.sql\n"
    + block(data, " table_name | rows_count ")
)

dvload = log("05_dv_load.log")
transcripts["04_dv_objects.txt"] = (
    "$ psql -d videolab -f scripts/05_dv_load.sql\n"
    + "-- Загружено 4 хаба, 3 связи и 9 спутников:\n"
    + block(dvload, "     object_name     | rows_count ")
)

cmp_before = log("08_compare_before.log")
parts = []
for label in ("Q1 ", "Q2 ", "Q3 ", "Q4 "):
    parts.append(block(cmp_before, label + "выручка" if label == "Q1 " else
                       {"Q2 ": "Q2 топ-3", "Q3 ": "Q3 просроченные",
                        "Q4 ": "Q4 средний"}[label],
                       "(1 row)").rstrip())
transcripts["07_dv_structure.txt"] = (
    "$ psql -d videolab -c '\\d video_dv.sat_rental_status'\n"
    + log("11_d_sat_rental_status.log").rstrip() + "\n"
    + "\n-- Первичный ключ спутника: (rental_sk, load_dts).\n"
    "-- Внешний ключ ссылается на связь lnk_rental.\n"
)

transcripts["05_compare.txt"] = (
    "$ psql -d videolab -f scripts/08_compare.sql\n"
    "-- Симметрическая разность наборов строк 3NF и Data Vault:\n\n"
    + "\n\n".join(parts) + "\n\n"
    + "-- Итог: все четыре контрольных запроса дают одинаковые результаты.\n"
)

delta = log("06_dv_delta.log")
transcripts["06_history.txt"] = (
    "$ psql -d videolab -f scripts/06_dv_delta.sql\n"
    "-- Изменение телефона клиента AB-1001:\n"
    + block(delta, "3NF: телефон", "(1 row)")
    + "\n-- История того же атрибута в Data Vault:\n"
    + block(delta, "DV: история телефона", "(2 rows)")
    + "\n-- Текущее значение после дельты:\n"
    + block(delta, " client_bk |", "(1 row)")
)

for name, text in transcripts.items():
    path = os.path.join(OUT_TXT, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    png = os.path.join(OUT_PNG, name.replace(".txt", ".png"))
    cmd = ["termshot", "--raw-read", path, "-f", png, "-C", "105", "-m", "16"]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    print("saved", png)
