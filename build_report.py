# -*- coding: utf-8 -*-
"""Сборка отчёта по лабораторной работе «Pig и Hive» в формате DOCX.

Оформление повторяет ПРИМЕР ВЫПОЛНЕНИЯ.docx и ГОСТ 7.32-2017:
A4, поля 3/1/2/2 см, Times New Roman 14 pt, интервал 1,5,
абзацный отступ 1,0 см, выравнивание по ширине, нумерация страниц
в нижнем колонтитуле (на титульном листе номер скрыт).

Номера страниц в содержании берутся из toc_pages.json, который
формируется скриптом measure_pages.py после пробной конвертации в PDF.
"""
import json
import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_LINE_SPACING,
                            WD_TAB_ALIGNMENT, WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(BASE),
                   "ОТЧЕТ_Лабораторная_3NF_DataVault.docx")
TOC_PAGES = os.path.join(BASE, "toc_pages.json")

FONT = "Times New Roman"
MONO = "Courier New"
TEXT_WIDTH = 17.0  # см

# ---------------------------------------------------------------------------
# Структура отчёта (используется для содержания)
# ---------------------------------------------------------------------------
OUTLINE = [
    (1, "ВВЕДЕНИЕ"),
    (1, "ОСНОВНАЯ ЧАСТЬ"),
    (2, "1 ТЕОРЕТИЧЕСКИЕ ОСНОВЫ И ПРЕДМЕТНАЯ ОБЛАСТЬ"),
    (3, "1.1 Анализ примера выполнения задания"),
    (3, "1.2 Выбор варианта и описание предметной области"),
    (3, "1.3 Среда реализации и методика выполнения"),
    (2, "2 ДАТАЛОГИЧЕСКАЯ МОДЕЛЬ В ТРЕТЬЕЙ НОРМАЛЬНОЙ ФОРМЕ"),
    (3, "2.1 Проектирование структуры"),
    (3, "2.2 Документированный SQL-код создания базы данных"),
    (3, "2.3 Загрузка данных и контрольные запросы"),
    (2, "3 ДАТАЛОГИЧЕСКАЯ МОДЕЛЬ DATA VAULT"),
    (3, "3.1 Компоненты модели и правила моделирования"),
    (3, "3.2 Документированный SQL-код создания базы данных"),
    (3, "3.3 Загрузка данных и получение текущих значений"),
    (2, "4 СРАВНЕНИЕ МОДЕЛЕЙ"),
    (3, "4.1 Сверка результатов контрольных запросов"),
    (3, "4.2 Поведение моделей при изменении данных"),
    (3, "4.3 Сравнительная характеристика моделей"),
    (1, "ЗАКЛЮЧЕНИЕ"),
    (1, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ"),
    (1, "ПРИЛОЖЕНИЕ А. SQL-КОД МОДЕЛИ 3NF"),
    (1, "ПРИЛОЖЕНИЕ Б. SQL-КОД МОДЕЛИ DATA VAULT"),
    (1, "ПРИЛОЖЕНИЕ В. СКРИПТ СВЕРКИ РЕЗУЛЬТАТОВ"),
]

ACTUAL = []


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def set_run_font(run, name=FONT, size=None, bold=None, italic=None,
                 color=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def style_font(style, name=FONT, size=14, bold=None, italic=None):
    style.font.name = name
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def configure_styles(doc):
    normal = doc.styles["Normal"]
    style_font(normal, size=14)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.widow_control = True

    for name, align, before, after in (
        ("Heading 1", WD_ALIGN_PARAGRAPH.CENTER, 0, 10),
        ("Heading 2", WD_ALIGN_PARAGRAPH.LEFT, 10, 6),
        ("Heading 3", WD_ALIGN_PARAGRAPH.LEFT, 8, 4),
    ):
        st = doc.styles[name]
        style_font(st, size=14, bold=True)
        pf = st.paragraph_format
        pf.alignment = align
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0)
        pf.line_spacing = 1.5
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
        pf.page_break_before = False

    # Язык документа — русский (влияет на проверку орфографии и переносы).
    rpr = normal.element.get_or_add_rPr()
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "ru-RU")
    lang.set(qn("w:eastAsia"), "ru-RU")
    rpr.append(lang)


def para(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.0,
         size=14, bold=False, italic=False, before=0, after=0,
         line=1.5, keep=False, style=None):
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent)
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = keep
    if text:
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
    return p


def h(level, text):
    ACTUAL.append((level, text))
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    set_run_font(run, size=14, bold=True)
    if level == 1:
        p.paragraph_format.page_break_before = True
    return p


def bullet(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    run = p.add_run("– " + text)
    set_run_font(run, size=14)
    return p


def caption(text, kind="Рисунок"):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(4)
    pf.space_after = Pt(10)
    run = p.add_run(text)
    set_run_font(run, size=12, italic=True)
    return p


def table_caption(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, size=12)
    return p


def listing_caption(text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, size=12, italic=True)
    return p


def shade(paragraph, fill="F2F2F2"):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)
    border = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "12")
    left.set(qn("w:space"), "6")
    left.set(qn("w:color"), "A6A6A6")
    border.append(left)
    ppr.append(border)


def code(text, size=9, keep=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0.2)
    pf.right_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(2)
    pf.space_after = Pt(8)
    pf.keep_together = keep
    run = p.add_run(text.rstrip("\n"))
    set_run_font(run, name=MONO, size=size)
    shade(p)
    return p


def add_table(caption_text, headers, rows, widths, numeric=(), size=12,
              header_fill="D9E2F3"):
    table_caption(caption_text)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, w in (("left", 80), ("right", 80), ("top", 30), ("bottom", 30)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(w))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    cs = OxmlElement("w:cantSplit")
    trPr.append(cs)

    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(text)
        set_run_font(run, size=size, bold=True)
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), header_fill)
        tcPr.append(shd)

    for row in rows:
        r = table.add_row()
        trPr = r._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for i, text in enumerate(row):
            cell = r.cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if i in numeric
                           else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(text))
            set_run_font(run, size=size)
    # небольшой отступ после таблицы
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    return table


def figure(path, caption_text, width=15.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(6)
    pf.space_after = Pt(2)
    pf.keep_with_next = True
    run = p.add_run()
    run.add_picture(os.path.join(BASE, path), width=Cm(width))
    caption(caption_text)


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    set_run_font(run, size=12)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE   \\* MERGEFORMAT "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = "1"
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    for el in (fld1, instr, fld2, txt, fld3):
        run._r.append(el)
    # первый титульный колонтитул оставляем пустым
    first = section.first_page_footer
    first.is_linked_to_previous = False
    if first.paragraphs:
        first.paragraphs[0].text = ""


def page_for(text):
    if not os.path.exists(TOC_PAGES):
        return "0"
    data = json.load(open(TOC_PAGES, encoding="utf-8"))
    return str(data.get(text, "0"))


def add_toc():
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = True
    run = p.add_run("СОДЕРЖАНИЕ")
    set_run_font(run, size=14, bold=True)

    for level, text in OUTLINE:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.75 * (level - 1))
        pf.line_spacing = 1.15
        pf.space_before = Pt(0)
        pf.space_after = Pt(2)
        pf.tab_stops.add_tab_stop(Cm(TEXT_WIDTH), WD_TAB_ALIGNMENT.RIGHT,
                                  WD_TAB_LEADER.DOTS)
        run = p.add_run(text)
        set_run_font(run, size=13)
        run = p.add_run("\t" + page_for(text))
        set_run_font(run, size=13)


# ---------------------------------------------------------------------------
# Документ
# ---------------------------------------------------------------------------
doc = Document()
configure_styles(doc)

section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.left_margin = Cm(3.0)
section.right_margin = Cm(1.0)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(2.0)
section.header_distance = Cm(1.25)
section.footer_distance = Cm(1.25)
add_page_number_footer(section)

doc.core_properties.title = ("Проектирование базы данных в моделях 3NF "
                             "и Data Vault")
doc.core_properties.author = "К. К. Иванов"
doc.core_properties.subject = "Лабораторная работа № 2"

# ------------------------------- Титульный лист ----------------------------
def title_line(text, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, after=0,
               size=14, before=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)


title_line("Министерство науки и высшего образования Российской Федерации")
title_line("Федеральное государственное автономное учреждение")
title_line("высшего образования")
title_line("МОСКОВСКИЙ ПОЛИТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ", bold=True)
title_line("(МОСКОВСКИЙ ПОЛИТЕХ)", bold=True, after=30)
title_line("Факультет информационных технологий",
           align=WD_ALIGN_PARAGRAPH.LEFT)
title_line("Кафедра «Прикладная информатика»",
           align=WD_ALIGN_PARAGRAPH.LEFT)
title_line("Форма обучения: очная", align=WD_ALIGN_PARAGRAPH.LEFT, after=40)

for _ in range(3):
    title_line("")

title_line("Лабораторная работа № 2", after=0)
title_line("Тема: «Проектирование базы данных в моделях 3NF", after=0)
title_line("и Data Vault»", after=0)
title_line("по дисциплине «Хранилища данных»", after=40)

for _ in range(4):
    title_line("")

p = doc.add_paragraph()
pf = p.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
pf.first_line_indent = Cm(0)
pf.line_spacing = 1.5
pf.space_after = Pt(0)
pf.tab_stops.add_tab_stop(Cm(4.5), WD_TAB_ALIGNMENT.LEFT)
pf.tab_stops.add_tab_stop(Cm(11.5), WD_TAB_ALIGNMENT.LEFT)
run = p.add_run("Студент\t_________________\t___________________")
set_run_font(run, size=14)

p = doc.add_paragraph()
pf = p.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
pf.first_line_indent = Cm(0)
pf.line_spacing = 1.5
pf.space_after = Pt(0)
pf.tab_stops.add_tab_stop(Cm(4.5), WD_TAB_ALIGNMENT.LEFT)
pf.tab_stops.add_tab_stop(Cm(11.5), WD_TAB_ALIGNMENT.LEFT)
run = p.add_run("\t(личная подпись)\t(К. К. Иванов)")
set_run_font(run, size=11)

for _ in range(3):
    title_line("")

title_line("Москва 2026")

# ------------------------------- Содержание --------------------------------
add_toc()

# ------------------------------- Введение ----------------------------------
h(1, "ВВЕДЕНИЕ")
para("При проектировании хранилищ данных выбор модели организации данных "
     "определяет, насколько легко система будет развиваться, хранить историю "
     "изменений и объединять данные из разных источников. Классическая "
     "реляционная модель в третьей нормальной форме (3NF) хорошо подходит "
     "для оперативных систем, но при переносе в хранилище данных сталкивается "
     "с каскадными изменениями структуры и потерей истории. Альтернативу "
     "предлагает архитектура Data Vault, разработанная Дэном Линстедтом и "
     "описанная в цикле статей на сайте DWH-Club.")
para("Целью лабораторной работы является изучение методики моделирования "
     "Data Vault и сравнение её с моделью 3NF на одном и том же примере путём "
     "реализации обеих структур в СУБД PostgreSQL.")
para("Для достижения цели поставлены следующие задачи:")
bullet("изучить пример выполнения задания — цикл статей о Data Vault и "
       "правила построения хабов, связей и спутников;");
bullet("выбрать один из предложенных вариантов и описать предметную область;")
bullet("спроектировать и реализовать в PostgreSQL структуру базы данных в "
       "соответствии с моделью 3NF;")
bullet("спроектировать и реализовать в PostgreSQL структуру базы данных в "
       "соответствии с моделью Data Vault;")
bullet("представить обе модели в виде даталогических моделей и "
       "задокументированного SQL-кода;")
bullet("проверить эквивалентность моделей на контрольных запросах и "
       "сравнить их поведение при изменении данных.")
para("Объектом исследования выступает автоматизированная система учёта "
     "видеопроката (вариант 14), предметом — методы структурного "
     "моделирования данных для оперативной обработки и хранилища данных.")

# ------------------------------- Раздел 1 ----------------------------------
h(1, "ОСНОВНАЯ ЧАСТЬ")
h(2, "1 ТЕОРЕТИЧЕСКИЕ ОСНОВЫ И ПРЕДМЕТНАЯ ОБЛАСТЬ")
h(3, "1.1 Анализ примера выполнения задания")
para("В качестве примера использован цикл статей «Все о Data Vault» "
     "(http://www.dwh-club.com/ru/dwh-bi-articles/vse-o-data-vault.html), "
     "состоящий из пяти частей и посвящённый методике моделирования "
     "хранилищ данных. В первой статье дано определение: Data Vault — это "
     "набор уникально связанных нормализованных таблиц, содержащих детальные "
     "данные, отслеживающих историю изменений и предназначенных для поддержки "
     "одной или нескольких функциональных областей бизнеса. Методика "
     "сочетает свойства третьей нормальной формы и схемы «звезда».")
para("Автор выделяет три базовых компонента модели, их назначение приведено "
     "в таблице 1.")
add_table(
    "Таблица 1 – Базовые компоненты модели Data Vault",
    ["Компонент", "Назначение", "Обязательные атрибуты"],
    [
        ["Хаб (Hub)", "Уникальный список бизнес-ключей объекта",
         "суррогатный ключ, бизнес-ключ, load_dts, rec_src"],
        ["Связь (Link)", "Отношение между двумя и более хабами; транзакция",
         "ключи хабов, load_dts, rec_src"],
        ["Спутник (Satellite)", "Контекст и история изменений атрибутов",
         "ключ родителя, load_dts, атрибуты, rec_src"],
    ],
    widths=[3.6, 6.4, 7.0],
)
para("Порядок моделирования: сначала определяются бизнес-ключи и хабы, "
     "затем отношения между ними превращаются в связи, после чего "
     "описательные атрибуты распределяются по спутникам с учётом скорости "
     "изменения. Во второй статье цикла на примере базы Northwind показано "
     "преобразование оперативной модели 3NF: таблицы Customers, Products, "
     "Employees стали хабами, Orders и Order Details — связями, а "
     "изменяемые поля — спутниками. Важным правилом является то, что ключи "
     "хабов не мигрируют в другие хабы, а соединяются только через связи; "
     "спутники не имеют собственных суррогатных ключей.")
para("Для дат загрузки в статьях рассматриваются три стиля: классический "
     "(только load_dts), целочисленная ссылка на таблицу дат и добавление "
     "load_end_dts. В настоящей работе применён классический стиль: текущее "
     "значение выбирается как запись спутника с максимальной датой load_dts. "
     "Это упрощает загрузку и в то же время сохраняет полную историю.")

h(3, "1.2 Выбор варианта и описание предметной области")
para("Из предложенных вариантов выбран вариант 14 — «Система учета в "
     "видеопрокате». Он содержит минимальное число сущностей и бизнес-ключей, "
     "что позволяет компактно реализовать обе модели и полноценно показать "
     "их различие. Предметная область описывает работу видеопроката: "
     "пользователь оформляет абонемент, выбирает фильм, получает физическую "
     "копию на прокат и возвращает её; за прокат взимается плата.")
para("Ключевые объекты и их бизнес-ключи приведены в таблице 2. Бизнес-ключи "
     "используются в хабах модели Data Vault и как естественные идентификаторы "
     "в модели 3NF.")
add_table(
    "Таблица 2 – Объекты предметной области и бизнес-ключи",
    ["Объект", "Бизнес-ключ", "Комментарий"],
    [
        ["Клиент", "Номер абонемента (AB-1001)", "Выдаётся при регистрации"],
        ["Фильм", "Название + год выхода", "Один фильм — много копий"],
        ["Копия фильма", "Инвентарный номер (INV-0001)", "Физический диск"],
        ["Жанр", "Название жанра", "Справочник"],
        ["Прокат", "Номер квитанции (R-0001)", "Факт выдачи диска клиенту"],
    ],
    widths=[3.8, 5.0, 8.2],
)

h(3, "1.3 Среда реализации и методика выполнения")
para("Реализация выполнена в СУБД PostgreSQL 16.16, установленной через "
     "Homebrew. Локальный кластер инициализирован в каталоге /tmp/pgdata_lab2 "
     "и запущен на порту 55432 с сокетом в /tmp; база данных называется "
     "videolab. Запросы выполнялись клиентом psql. Версии и режим подтверждены "
     "выводом команды, приведённым на рисунке 1.")
figure("screenshots/01_versions.png",
       "Рисунок 1 – Версия PostgreSQL и состояние сервера")
para("Каждая модель размещена в отдельной схеме базы данных: video_3nf и "
     "video_dv. Это позволяет хранить обе структуры одновременно и "
     "выполнять сверку запросов в рамках одного экземпляра СУБД. Исходные "
     "данные загружаются в схему video_3nf, а модель Data Vault наполняется "
     "из неё операторами INSERT … SELECT — тем самым воспроизводится "
     "типичный ETL-процесс «источник → хранилище».")
para("Все скрипты снабжены комментариями и сохранены в каталоге scripts. "
     "Файл run_all.sh выполняет их в определённом порядке и записывает вывод в "
     "каталог output. Проверка корректности проводилась в три этапа: "
     "сравнение результатов четырёх контрольных запросов, анализ симметрической "
     "разности их строк и эксперименты с изменением атрибутов в источнике.")

# ------------------------------- Раздел 2 ----------------------------------
h(2, "2 ДАТАЛОГИЧЕСКАЯ МОДЕЛЬ В ТРЕТЬЕЙ НОРМАЛЬНОЙ ФОРМЕ")
h(3, "2.1 Проектирование структуры")
para("Модель 3NF отражает текущее состояние operational системы видеопроката. "
     "Она состоит из пяти таблиц: genre, film, client, film_copy и rental. "
     "Структура таблиц и связи между ними показаны на рисунке 2, а назначение "
     "таблиц приведено в таблице 3.")
figure("diagrams/fig1_3nf.png",
       "Рисунок 2 – Даталогическая модель 3NF", width=16.5)
add_table(
    "Таблица 3 – Структура модели 3NF",
    ["Таблица", "Первичный ключ", "Внешние ключи", "Назначение"],
    [
        ["genre", "genre_id", "–", "Справочник жанров"],
        ["film", "film_id", "genre_id → genre", "Фильмы и тарифы"],
        ["client", "client_id", "–", "Клиенты и контакты"],
        ["film_copy", "copy_id", "film_id → film", "Физические копии"],
        ["rental", "rental_id", "copy_id, client_id", "Факты проката"],
    ],
    widths=[3.0, 3.4, 4.6, 6.0],
)
para("Все неключевые атрибуты зависят только от первичного ключа своей "
     "таблицы. Так, название жанра хранится один раз в таблице genre, а не "
     "повторяется в каждой строке film; этим устраняется транзитивная "
     "зависимость. Номера абонемента и квитанции объявлены UNIQUE, то есть "
     "являются дополнительными естественными ключами. На таблице rental "
     "наложены проверочные ограничения на даты и суммы, а также частичный "
     "индекс для поиска невозвращённых дисков.")

h(3, "2.2 Документированный SQL-код создания базы данных")
para("Скрипт 01_3nf_schema.sql создаёт схему, пять таблиц, индексы и "
     "комментарии (COMMENT ON TABLE / COLUMN). Фрагмент кода для таблицы "
     "rental приведён в листинге 1; полный текст — в приложении А.")
listing_caption("Листинг 1 – Создание таблицы rental (модель 3NF)")
code("CREATE TABLE rental (\n"
     "    rental_id    INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,\n"
     "    receipt_no   VARCHAR(30)  NOT NULL UNIQUE,\n"
     "    copy_id      INTEGER      NOT NULL REFERENCES film_copy (copy_id),\n"
     "    client_id    INTEGER      NOT NULL REFERENCES client (client_id),\n"
     "    issued_on    DATE         NOT NULL,\n"
     "    due_on       DATE         NOT NULL,\n"
     "    returned_on  DATE,\n"
     "    rental_price NUMERIC(8,2) NOT NULL,\n"
     "    deposit      NUMERIC(8,2) NOT NULL DEFAULT 0,\n"
     "    CONSTRAINT ck_rental_dates CHECK\n"
     "        (due_on >= issued_on AND\n"
     "         (returned_on IS NULL OR returned_on >= issued_on)),\n"
     "    CONSTRAINT ck_rental_sum CHECK (rental_price >= 0 AND deposit >= 0)\n"
     ");\n"
     "COMMENT ON TABLE rental IS 'Факт выдачи фильма клиенту';\n"
     "CREATE INDEX idx_rental_due ON rental (due_on) WHERE returned_on IS NULL;")
para("Структура tables и ограничения подтверждаются командами psql "
     "\\dt и \\d; фрагмент вывода приведён на рисунке 3.")
figure("screenshots/02_3nf_ddl.png",
       "Рисунок 3 – Результат создания схемы 3NF и описание таблицы rental",
       width=16.0)

h(3, "2.3 Загрузка данных и контрольные запросы")
para("В схему 3NF загружено 3 жанра, 5 фильмов, 6 клиентов, 8 копий и 12 "
     "прокатов — всего 34 записи (рисунок 4).")
figure("screenshots/03_3nf_data.png",
       "Рисунок 4 – Число записей в таблицах модели 3NF", width=15.0)
para("Для сравнения моделей определены четыре контрольных запроса: Q1 — "
     "выручка по жанрам, Q2 — три клиента с наибольшим числом прокатов, "
     "Q3 — просроченные прокаты на дату 2026-03-10, Q4 — средняя "
     "продолжительность проката по фильмам. Результаты до изменения данных "
     "приведены в таблицах 4–7.")
add_table(
    "Таблица 4 – Результат запроса Q1: выручка по жанрам",
    ["Жанр", "Прокатов", "Выручка, руб."],
    [["фантастика", "5", "1 620,00"],
     ["драма", "5", "1 180,00"],
     ["комедия", "2", "360,00"]],
    widths=[6.0, 4.0, 6.0],
    numeric={1, 2},
)
add_table(
    "Таблица 5 – Результат запроса Q2: топ-3 клиентов",
    ["Абонемент", "Клиент", "Прокатов", "Сумма, руб."],
    [["AB-1003", "Сидорова Анна Сергеевна", "3", "840,00"],
     ["AB-1001", "Иванов Иван Иванович", "2", "600,00"],
     ["AB-1004", "Кузнецов Михаил Юрьевич", "2", "600,00"]],
    widths=[3.0, 6.5, 3.0, 3.5],
    numeric={2, 3},
)
add_table(
    "Таблица 6 – Результат запроса Q3: просроченные прокаты",
    ["Квитанция", "Абонемент", "Клиент", "Фильм", "Срок возврата"],
    [["R-0012", "AB-1003", "Сидорова Анна Сергеевна",
      "Побег из Шоушенка", "2026-03-08"]],
    widths=[2.6, 2.8, 4.6, 4.5, 2.5],
    size=10,
)
add_table(
    "Таблица 7 – Результат запроса Q4: средний срок проката",
    ["Фильм", "Прокатов", "Среднее, дней"],
    [["Гагарин: Первый в космосе", "2", "2,00"],
     ["Криминальное чтиво", "1", "2,00"],
     ["Назад в будущее", "3", "2,00"],
     ["Операция Ы", "2", "2,00"],
     ["Побег из Шоушенка", "3", "2,00"]],
    widths=[9.0, 3.5, 3.5],
    numeric={1, 2},
)
para("Запрос Q3 возвращает одну строку: фильм по квитанции R-0012 не был "
     "возвращён к отчётной дате. Остальные показатели дают ожидаемые значения "
     "и используются ниже как эталон для Data Vault.")

# ------------------------------- Раздел 3 ----------------------------------
h(2, "3 ДАТАЛОГИЧЕСКАЯ МОДЕЛЬ DATA VAULT")
h(3, "3.1 Компоненты модели и правила моделирования")
para("Модель Data Vault построена в схеме video_dv и включает 16 таблиц: "
     "4 хаба, 3 связи и 9 спутников. Хабы и связи показаны на рисунке 5, "
     "спутники — на рисунке 6.")
figure("diagrams/fig2_dv_core.png",
       "Рисунок 5 – Даталогическая модель Data Vault: хабы и связи", width=16.5)
figure("diagrams/fig3_dv_satellites.png",
       "Рисунок 6 – Даталогическая модель Data Vault: спутники", width=16.5)
para("Стрелки на рисунке 6 показывают, к какому родительскому объекту — хабу "
     "или связи — относится каждый спутник. Первичный ключ спутника состоит "
     "из ключа родителя и даты загрузки load_dts; собственный суррогатный "
     "ключ спутник не имеет.")
add_table(
    "Таблица 8 – Состав модели Data Vault",
    ["Класс", "Таблицы", "Число", "Назначение"],
    [
        ["Хабы", "hub_film, hub_client, hub_copy, hub_genre", "4",
         "Бизнес-ключи без описательных атрибутов"],
        ["Связи", "lnk_film_genre, lnk_film_copy, lnk_rental", "3",
         "Отношения и транзакции"],
        ["Спутники", "sat_film_desc, sat_film_price, sat_client_identity, "
         "sat_client_contact, sat_copy_static, sat_copy_status, sat_genre, "
         "sat_rental_facts, sat_rental_status", "9",
         "Контекст и история изменений"],
    ],
    widths=[2.6, 6.6, 1.6, 5.2],
    numeric={2},
    size=10,
)
para("Соблюдены ключевые правила архитектуры: бизнес-ключи хабов неизменны; "
     "хабы соединяются только связями; в связи мигрируют ключи хабов; "
     "спутники ссылаются на ключ родителя и дату загрузки и не имеют собственных "
     "суррогатных ключей. Атрибуты разделены по скорости изменения: например, "
     "описание фильма и его тариф лежат в разных спутниках, а контактные "
     "данные клиента отделены от паспортных. Это позволяет при изменении "
     "тарифа добавить одну строку в sat_film_price, не копируя остальные "
     "атрибуты фильма.")

h(3, "3.2 Документированный SQL-код создания базы данных")
para("Каждая таблица хаба содержит суррогатный ключ, бизнес-ключ с "
     "ограничением UNIQUE, дату загрузки load_dts и источник rec_src. "
     "Фрагмент кода приведён в листинге 2.")
listing_caption("Листинг 2 – Создание хаба и спутника в Data Vault")
code("CREATE TABLE hub_copy (\n"
     "    copy_sk  BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,\n"
     "    copy_bk  VARCHAR(30) NOT NULL UNIQUE,\n"
     "    load_dts TIMESTAMP NOT NULL DEFAULT now(),\n"
     "    rec_src  VARCHAR(50) NOT NULL\n"
     ");\n"
     "COMMENT ON TABLE hub_copy IS 'Хаб физической копии';\n\n"
     "CREATE TABLE sat_copy_status (\n"
     "    copy_sk          BIGINT NOT NULL REFERENCES hub_copy (copy_sk),\n"
     "    load_dts         TIMESTAMP NOT NULL,\n"
     "    condition_status VARCHAR(20) NOT NULL,\n"
     "    rec_src          VARCHAR(50) NOT NULL,\n"
     "    PRIMARY KEY (copy_sk, load_dts)\n"
     ");")
para("Структура спутника подтверждена выводом команды \\d (рисунок 7): "
     "первичный ключ составной, внешний ключ ссылается на связь lnk_rental.")
figure("screenshots/07_dv_structure.png",
       "Рисунок 7 – Описание спутника sat_rental_status", width=16.0)

h(3, "3.3 Загрузка данных и получение текущих значений")
para("Загрузка выполнена скриптом 05_dv_load.sql в порядке «хабы → связи → "
     "спутники». Все строки первой загрузки получили дату 2026-03-10 09:00:00 "
     "и источник video_3nf.initial. Для получения текущей картинки созданы "
     "четыре представления: v_film_current, v_client_current, "
     "v_copy_current и v_rental_current. В них для каждого ключа выбирается "
     "строка спутника с максимальной load_dts с помощью LATERAL … ORDER BY "
     "load_dts DESC LIMIT 1. На их базе построено представление "
     "v_rental_detail_dv, объединяющее данные всех хабов и связей.")
figure("screenshots/04_dv_objects.png",
       "Рисунок 8 – Число загруженных объектов Data Vault", width=16.0)
para("Полный текст скриптов загрузки и представлений приведён в приложении Б.")

# ------------------------------- Раздел 4 ----------------------------------
h(2, "4 СРАВНЕНИЕ МОДЕЛЕЙ")
h(3, "4.1 Сверка результатов контрольных запросов")
para("Скрипт 08_compare.sql строит по два набора строк для каждого запроса "
     "(один из 3NF, другой из Data Vault) и вычисляет симметрическую разность "
     "оператором EXCEPT в обе стороны. Результаты сверки до изменения данных "
     "приведены в таблице 9 и на рисунке 9.")
add_table(
    "Таблица 9 – Сверка результатов 3NF и Data Vault",
    ["Запрос", "Показатель", "Расхождений"],
    [["Q1", "Выручка по жанрам", "0"],
     ["Q2", "Топ-3 клиентов", "0"],
     ["Q3", "Просроченные прокаты", "0"],
     ["Q4", "Средний срок проката", "0"]],
    widths=[3.0, 9.0, 4.0],
    numeric={2},
)
figure("screenshots/05_compare.png",
       "Рисунок 9 – Результат автоматической сверки запросов", width=16.0)
para("Все четыре набора строк совпали. Это подтверждает, что модель Data "
     "Vault, несмотря на иное физическое представление, сохраняет бизнес-"
     "семантику оперативной модели и может использоваться для тех же "
     "аналитических задач.")

h(3, "4.2 Поведение моделей при изменении данных")
para("Для проверки истории выполнен скрипт 06_dv_delta.sql: в источнике "
     "изменены телефон клиента AB-1001, тариф фильма «Побег из Шоушенка», "
     "состояние копии INV-0002 и статус проката R-0012. Затем в спутники Data "
     "Vault вставлены новые строки с датой загрузки 2026-03-12 11:30:00 и "
     "источником video_3nf.delta. Различие показано в таблице 10.")
add_table(
    "Таблица 10 – Изменение атрибутов в двух моделях",
    ["Изменение", "Модель 3NF", "Модель Data Vault"],
    [
        ["Телефон AB-1001", "UPDATE: старый номер утрачен",
         "2 строки в sat_client_contact, обе версии доступны"],
        ["Тариф фильма", "UPDATE: старое значение утрачено",
         "2 строки в sat_film_price (120 и 130 руб.)"],
        ["Состояние копии", "UPDATE: история недоступна",
         "2 строки в sat_copy_status (fair и good)"],
        ["Возврат R-0012", "UPDATE: дата возврата перезаписана",
         "2 строки в sat_rental_status (issued и returned)"],
    ],
    widths=[4.0, 5.8, 7.2],
    size=11,
)
figure("screenshots/06_history.png",
       "Рисунок 10 – История изменений атрибута в Data Vault", width=16.0)
para("После дельты контрольные запросы Q1–Q4 снова дали одинаковые "
     "результаты: разность равна нулю для всех четырёх наборов, а запрос "
     "Q3 вернул пустое множество, поскольку прокат R-0012 был закрыт. "
     "Таким образом, модель Data Vault обеспечивает и актуальность данных, "
     "и сохранение истории без перезаписи.")

h(3, "4.3 Сравнительная характеристика моделей")
add_table(
    "Таблица 11 – Сравнение модели 3NF и модели Data Vault",
    ["Критерий", "3NF", "Data Vault"],
    [
        ["Число таблиц в примере", "5", "16"],
        ["Хранение истории", "Требует доп. таблиц или дат в ключе",
         "Встроено в спутники через load_dts"],
        ["Изменение описания", "UPDATE перезаписывает значение",
         "INSERT новой строки спутника"],
        ["Связи", "Внешние ключи, часто иерархия",
         "Связи между хабами, произвольный граф"],
        ["Бизнес-ключи", "Могут отсутствовать (суррогаты)",
         "Обязательны и неизменны в хабах"],
        ["Трассируемость", "Ограничена",
         "Каждая строка имеет load_dts и rec_src"],
        ["Сложность запросов", "Простая, 3–5 JOIN",
         "Выше: нужно выбирать текущую строку спутника"],
        ["Типовая область применения", "Оперативные системы (OLTP)",
         "Корпоративные хранилища данных"],
    ],
    widths=[4.4, 5.8, 6.8],
    size=11,
)
para("Модель 3NF выигрывает в простоте и скорости запросов, но при "
     "необходимости хранить историю требует включения даты в первичный ключ "
     "или создания дополнительных версионных таблиц, что вызывает каскадные "
     "изменения. Data Vault обеспечивает большую гибкость: новый источник или "
     "новый атрибут добавляется отдельной таблицей без перестройки существующей "
     "модели, а история обеспечивается самой структурой. Плата за это — "
     "большее число таблиц и более сложные запросы, для которых требуются "
     "представления текущей картинки.")

# ------------------------------- Заключение --------------------------------
h(1, "ЗАКЛЮЧЕНИЕ")
para("В ходе лабораторной работы изучен цикл статей «Все о Data Vault» с "
     "сайта DWH-Club и реализованы две модели данных для системы учёта "
     "видеопроката (вариант 14) в СУБД PostgreSQL 16.16.")
para("Модель 3NF включает пять таблиц с явно объявленными первичными и "
     "внешними ключами, проверочными ограничениями и индексами. Модель Data "
     "Vault включает 4 хаба, 3 связи и 9 спутников; все строки спутников "
     "содержат дату загрузки и источник данных, что обеспечивает историю и "
     "трассируемость. Обе модели представлены даталогическими диаграммами и "
     "задокументированным SQL-кодом в приложениях.")
para("Проверка эквивалентности показала, что четыре контрольных запроса "
     "возвращают одинаковые результаты в обеих моделях. После дельтовой "
     "загрузки модель 3NF сохранила только новые значения, а Data Vault — "
     "все версии атрибутов, при этом текущие значения остались прежними. "
     "Это наглядно подтверждает основное преимущество архитектуры Data Vault "
     "для хранилищ данных.")
para("Таким образом, цель работы достигнута: освоены приёмы получения "
     "даталогической модели 3NF и преобразования её в модель Data Vault, "
     "навыки документирования SQL-кода и автоматической сверки результатов. "
     "Реализованные скрипты могут служить шаблоном для проектирования "
     "хранилища данных на более крупном предметном примере.")

# ------------------------------- Источники ---------------------------------
h(1, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")
sources = [
    "Все о Data Vault [Электронный ресурс] // DWH-Club. – URL: "
    "http://www.dwh-club.com/ru/dwh-bi-articles/vse-o-data-vault.html "
    "(дата обращения: 28.11.2026).",
    "Линстедт Д. Data Vault. Серия 1: Знакомство с Data Vault [Электронный "
    "ресурс] // DWH-Club. – URL: http://www.dwh-club.com/ru/dwh-bi-articles/"
    "data-vault-terminy-obekty-osnovy-arhitektury.html (дата обращения: "
    "28.11.2026).",
    "Линстедт Д. Data Vault. Серия 2: Компоненты Data Vault [Электронный "
    "ресурс] // DWH-Club. – URL: http://www.dwh-club.com/ru/dwh-bi-articles/"
    "data-vault-komponenty-arhitektury.html (дата обращения: 28.11.2026).",
    "Линстедт Д. Data Vault. Серия 3: Даты окончания действия и основы "
    "соединений [Электронный ресурс] // DWH-Club. – URL: "
    "http://www.dwh-club.com/ru/dwh-bi-articles/"
    "data-vault-daty-okonchaniya-zaprosy-soedinenii.html (дата обращения: "
    "28.11.2026).",
    "PostgreSQL 16 Documentation [Электронный ресурс]. – URL: "
    "https://www.postgresql.org/docs/16/ (дата обращения: 28.11.2026).",
    "ГОСТ 7.32-2017. Система стандартов по информации, библиотечному и "
    "издательскому делу. Отчёт о научно-исследовательской работе. "
    "Структура и правила оформления. – Москва : Стандартинформ, 2017. – 32 с.",
    "Кодд Э. Ф. Дальнейшая нормализация реляционной модели баз данных // "
    "Реляционная модель данных. – Москва : Мир, 1976. – С. 44–62.",
]
for i, text in enumerate(sources, 1):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.0)
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    run = p.add_run(f"{i}. {text}")
    set_run_font(run, size=14)

# ------------------------------- Приложение А ------------------------------
h(1, "ПРИЛОЖЕНИЕ А. SQL-КОД МОДЕЛИ 3NF")
para("Приложение содержит полные тексты скриптов создания схемы 3NF, "
     "загрузки данных и контрольных запросов. Скрипты запускались командой "
     "psql -h /tmp -p 55432 -U postgres -d videolab -f <файл>.")
for num, fname, desc in [
    ("А.1", "01_3nf_schema.sql", "Создание структуры 3NF"),
    ("А.2", "02_3nf_data.sql", "Загрузка тестовых данных"),
    ("А.3", "03_3nf_queries.sql", "Контрольные запросы"),
]:
    listing_caption(f"Листинг {num} – {desc} ({fname})")
    with open(os.path.join(BASE, "scripts", fname), encoding="utf-8") as fh:
        code(fh.read(), size=8.5, keep=False)

# ------------------------------- Приложение Б ------------------------------
h(1, "ПРИЛОЖЕНИЕ Б. SQL-КОД МОДЕЛИ DATA VAULT")
para("Приложение содержит скрипты создания хранилища Data Vault, "
     "первоначальной и дельтовой загрузки, а также контрольные запросы.")
for num, fname, desc in [
    ("Б.1", "04_dv_schema.sql", "Создание структуры Data Vault"),
    ("Б.2", "05_dv_load.sql", "Первоначальная загрузка и представления"),
    ("Б.3", "06_dv_delta.sql", "Дельтовая загрузка и проверка истории"),
    ("Б.4", "07_dv_queries.sql", "Контрольные запросы к Data Vault"),
]:
    listing_caption(f"Листинг {num} – {desc} ({fname})")
    with open(os.path.join(BASE, "scripts", fname), encoding="utf-8") as fh:
        code(fh.read(), size=8.5, keep=False)

# ------------------------------- Приложение В ------------------------------
h(1, "ПРИЛОЖЕНИЕ В. СКРИПТ СВЕРКИ РЕЗУЛЬТАТОВ")
para("Скрипт сверки строит пары наборов строк и выводит количество "
     "расхождений для каждого контрольного запроса.")
listing_caption("Листинг В.1 – Автоматическая сверка (08_compare.sql)")
with open(os.path.join(BASE, "scripts", "08_compare.sql"), encoding="utf-8") as fh:
    code(fh.read(), size=8.5, keep=False)

# ------------------------------- Сохранение --------------------------------
if ACTUAL != OUTLINE:
    print("ВНИМАНИЕ: порядок заголовков не совпадает с OUTLINE", file=sys.stderr)
    for a, b in zip(ACTUAL, OUTLINE):
        if a != b:
            print("  ожидалось", b, "получено", a, file=sys.stderr)
            break

with open(os.path.join(BASE, "outline.json"), "w", encoding="utf-8") as fh:
    json.dump(OUTLINE, fh, ensure_ascii=False, indent=2)

doc.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
