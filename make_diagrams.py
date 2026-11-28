# -*- coding: utf-8 -*-
"""Построение даталогических моделей (ER-диаграмм) лабораторной работы № 2.

Стрелки проводятся только по свободным коридорам между таблицами:
они не пересекают прямоугольники таблиц, а подписи к линиям не накладываются
на содержимое таблиц. Описание связей вынесено в подписи рисунков в отчёте.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "diagrams")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 8


def draw_table(ax, x, y, w, title, rows, face="#EAF1FB", edge="#4A6FA5",
               title_face="#D2E0F5", row_h=4.2, title_h=7.0, fs=6.8):
    """Таблица: x — левая граница, y — верхняя граница. Возвращает (x, y, w, h)."""
    h = title_h + row_h * len(rows)
    ax.add_patch(Rectangle((x, y - h), w, h, linewidth=0.8,
                           edgecolor=edge, facecolor=face, zorder=2))
    ax.add_patch(Rectangle((x, y - title_h), w, title_h, linewidth=0.8,
                           edgecolor=edge, facecolor=title_face, zorder=3))
    ax.text(x + w / 2, y - title_h / 2, title, ha="center", va="center",
            fontsize=fs + 0.4, fontweight="bold", color="#16263D", zorder=4)
    for i, row in enumerate(rows):
        ty = y - title_h - row_h * (i + 0.5)
        ax.text(x + 1.0, ty, row, ha="left", va="center", fontsize=fs,
                color="#243447", zorder=4)
        if i:
            ax.plot([x, x + w], [y - title_h - row_h * i] * 2,
                    color="#B8C6D9", linewidth=0.4, zorder=4)
    return (x, y, w, h)


def draw_parent(ax, x, y, w, name, link=False):
    """Небольшой блок родителя (хаба или связи) над спутниками."""
    h = 7.0
    face = "#F7D5D1" if link else "#DCDCDC"
    edge = "#B6584E" if link else "#6B7280"
    ax.add_patch(Rectangle((x, y - h), w, h, linewidth=0.8,
                           edgecolor=edge, facecolor=face, zorder=2))
    ax.text(x + w / 2, y - h / 2, name, ha="center", va="center",
            fontsize=6.8, fontweight="bold", color="#263238", zorder=4)
    return (x, y, w, h)


def poly_arrow(ax, points, color="#6B7280", lw=1.0):
    """Ломаная стрелка: все сегменты, кроме последнего, — линии."""
    for a, b in zip(points[:-2], points[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color,
                linewidth=lw, solid_capstyle="round", zorder=1)
    a, b = points[-2], points[-1]
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9,
                                 linewidth=lw, color=color, zorder=1))


def setup(title, w=7.2, h=4.6):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title(title, fontsize=9.5, fontweight="bold", pad=6)
    return fig, ax


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------- 3NF ----
fig, ax = setup("Даталогическая модель 3NF (вариант 14 — видеопрокат)")
draw_table(ax, 2, 88, 24, "genre", [
    "PK genre_id   INTEGER", "   genre_name VARCHAR(60)", "   description TEXT"])
draw_table(ax, 35, 88, 32, "film", [
    "PK film_id       INTEGER", "   title         VARCHAR(200)",
    "   release_year  INTEGER", "FK genre_id      INTEGER",
    "   age_rating    VARCHAR(10)", "   duration_min  INTEGER",
    "   daily_rate    NUMERIC(6,2)"])
draw_table(ax, 2, 50, 24, "client", [
    "PK client_id     INTEGER", "   ticket_number VARCHAR(20)",
    "   full_name     VARCHAR(150)", "   birth_date    DATE",
    "   phone, email  VARCHAR"])
draw_table(ax, 35, 44, 32, "film_copy", [
    "PK copy_id          INTEGER", "   inventory_number VARCHAR(30)",
    "FK film_id          INTEGER", "   acquired_on       DATE",
    "   condition_status VARCHAR(20)"])
draw_table(ax, 75, 68, 23, "rental", [
    "PK rental_id    INTEGER", "   receipt_no   VARCHAR(30)",
    "FK copy_id      INTEGER", "FK client_id    INTEGER",
    "   issued_on    DATE", "   due_on       DATE",
    "   returned_on  DATE", "   rental_price NUMERIC",
    "   deposit      NUMERIC"], row_h=3.8, fs=6.2)

# Все связи идут по пустым промежуткам, не заходя внутрь таблиц.
poly_arrow(ax, [(26, 76), (35, 76)])                 # genre -> film
poly_arrow(ax, [(51, 51.6), (51, 44)])               # film -> film_copy
poly_arrow(ax, [(67, 32), (75, 32)])                 # film_copy -> rental
poly_arrow(ax, [(14, 22), (14, 10), (86.5, 10), (86.5, 26.8)])  # client -> rental
ax.text(2, 3, "5 таблиц, 5 первичных и 5 внешних ключей. Жанр вынесен из film "
              "для устранения транзитивной зависимости.",
        fontsize=6.8, color="#374151")
save(fig, "fig1_3nf.png")


# -------------------------------- DV: хабы и связи -----------------------
fig, ax = setup("Даталогическая модель Data Vault: хабы и связи", w=7.4, h=4.6)
hub_style = dict(face="#EDEDED", edge="#6B7280", title_face="#DCDCDC")
lnk_style = dict(face="#FCE8E6", edge="#B6584E", title_face="#F7D5D1")

# Верхний ряд — хабы, нижний — связи. Порядок выбран так, чтобы каждая
# стрелка шла вертикально или с одним коротким поворотом в коридоре 40–57.
draw_table(ax, 2, 82, 22, "hub_genre", [
    "PK genre_sk BIGINT", "   genre_bk VARCHAR", "   load_dts TIMESTAMP",
    "   rec_src  VARCHAR"], **hub_style)
draw_table(ax, 28, 82, 22, "hub_film", [
    "PK film_sk  BIGINT", "   film_bk  VARCHAR", "   load_dts TIMESTAMP",
    "   rec_src  VARCHAR"], **hub_style)
draw_table(ax, 54, 82, 22, "hub_copy", [
    "PK copy_sk  BIGINT", "   copy_bk  VARCHAR", "   load_dts TIMESTAMP",
    "   rec_src  VARCHAR"], **hub_style)
draw_table(ax, 80, 82, 18, "hub_client", [
    "PK client_sk BIGINT", "   client_bk VARCHAR", "   load_dts TIMESTAMP",
    "   rec_src   VARCHAR"], **hub_style, fs=6.4)

draw_table(ax, 2, 40, 32, "lnk_film_genre", [
    "PK film_sk   BIGINT", "PK genre_sk  BIGINT", "   load_dts  TIMESTAMP",
    "   rec_src   VARCHAR"], **lnk_style)
draw_table(ax, 36, 40, 32, "lnk_film_copy", [
    "PK film_sk   BIGINT", "PK copy_sk   BIGINT", "   load_dts  TIMESTAMP",
    "   rec_src   VARCHAR"], **lnk_style)
draw_table(ax, 72, 40, 26, "lnk_rental", [
    "PK rental_sk BIGINT", "   rental_bk VARCHAR(30)", "FK client_sk BIGINT",
    "FK copy_sk   BIGINT", "   load_dts  TIMESTAMP", "   rec_src   VARCHAR"],
    **lnk_style, row_h=3.8, fs=6.3)

poly_arrow(ax, [(13, 57), (13, 40)])                 # genre -> lnk_film_genre
poly_arrow(ax, [(33, 57), (33, 40)])                 # film  -> lnk_film_genre
poly_arrow(ax, [(45, 57), (45, 40)])                 # film  -> lnk_film_copy
poly_arrow(ax, [(59, 57), (59, 40)])                 # copy  -> lnk_film_copy
poly_arrow(ax, [(70, 57), (78, 57), (78, 40)])       # copy  -> lnk_rental
poly_arrow(ax, [(89, 57), (89, 40)])                 # client-> lnk_rental
ax.text(2, 3, "Хабы (серый) хранят только бизнес-ключи. Связи (красный) "
              "соединяют хабы; lnk_rental — транзакционная связь.",
        fontsize=6.8, color="#374151")
save(fig, "fig2_dv_core.png")


# -------------------------------- DV: спутники ---------------------------
fig, ax = setup("Даталогическая модель Data Vault: спутники", w=7.4, h=4.6)

# (x, ширина, родитель, спутники: имя -> список атрибутов)
groups = [
    (1, 17, "hub_film", False, [
        ("sat_film_desc", ["title", "release_year", "duration_min", "age_rating"]),
        ("sat_film_price", ["daily_rate"]),
    ]),
    (22, 17, "hub_genre", False, [
        ("sat_genre", ["description"]),
    ]),
    (43, 17, "hub_client", False, [
        ("sat_client_identity", ["full_name", "birth_date"]),
        ("sat_client_contact", ["phone", "email"]),
    ]),
    (64, 17, "hub_copy", False, [
        ("sat_copy_static", ["acquired_on"]),
        ("sat_copy_status", ["condition_status"]),
    ]),
    (84, 14, "lnk_rental", True, [
        ("sat_rental_facts", ["issued_on", "due_on", "rental_price", "deposit"]),
        ("sat_rental_status", ["returned_on", "status"]),
    ]),
]

for x, w, parent, is_link, sats in groups:
    draw_parent(ax, x, 92, w, parent, link=is_link)
    cx = x + w / 2
    for idx, (name, attrs) in enumerate(sats):
        top = 70 if idx == 0 else 36
        draw_table(ax, x, top, w, name, ["load_dts"] + attrs,
                   face="#F5F5F5", edge="#8A8A8A", title_face="#E4E4E4",
                   row_h=3.0, title_h=5.5, fs=6.2)
        if idx == 0:
            poly_arrow(ax, [(cx, 85), (cx, top)])
        else:
            # Второй спутник той же группы обходит первый через боковой коридор.
            gx = x + w + 1.2 if x + w + 3 <= 100 else x - 1.2
            sx = cx + 4 if gx > cx else cx - 4
            poly_arrow(ax, [(sx, 85), (gx, 85), (gx, 42), (cx, 42), (cx, top)])

ax.text(2, 4, "Первичный ключ спутника = ключ родителя + load_dts. "
              "Атрибуты разделены по скорости изменения.",
        fontsize=6.8, color="#374151")
save(fig, "fig3_dv_satellites.png")
print("ready")
