# Видеопрокат: модель 3NF и Data Vault

Репозиторий: https://github.com/Kirushik-kir/videoprokat_lab3

Проект создан для лабораторной работы № 3 по git/GitHub. В репозиторий
помещён код лабораторной работы № 2: SQL-скрипты и инструменты, реализующие
базу данных видеопроката в моделях 3NF и Data Vault на PostgreSQL 16.

## Состав

- `scripts/` — задокументированный SQL:
  - `01_3nf_schema.sql`, `02_3nf_data.sql`, `03_3nf_queries.sql` — модель 3NF;
  - `04_dv_schema.sql`, `05_dv_load.sql`, `06_dv_delta.sql`, `07_dv_queries.sql` — Data Vault;
  - `08_compare.sql` — сверка результатов двух моделей;
  - `run_all.sh` — воспроизведение всех экспериментов.
- `diagrams/` — даталогические модели (3 хаба/связи/спутника и 3NF).
- `output/` — логи выполнения запросов `psql`.
- `screenshots/`, `transcripts/` — иллюстрации отчёта.
- `make_diagrams.py`, `make_screenshots.py`, `build_report.py`, `measure_pages.py` — генераторы диаграмм и отчёта.
- `toc_pages.json`, `outline.json` — служебные данные для содержания DOCX.

## Воспроизведение

```sh
./scripts/run_all.sh
python3 make_diagrams.py
python3 make_screenshots.py
python3 build_report.py
```
