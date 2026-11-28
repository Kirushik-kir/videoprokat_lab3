# -*- coding: utf-8 -*-
"""Определение номеров страниц заголовков по PDF для содержания отчёта.

Использование:
    python3 measure_pages.py report.pdf

Результат записывается в toc_pages.json и затем используется build_report.py.
"""
import json
import os
import re
import sys

from pypdf import PdfReader

BASE = os.path.dirname(os.path.abspath(__file__))
OUTLINE = json.load(open(os.path.join(BASE, "outline.json"), encoding="utf-8"))


def norm(text):
    text = text.replace("\u00ad", "").replace("\xa0", " ")
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def main():
    if len(sys.argv) < 2:
        print("usage: measure_pages.py <pdf>")
        return 1
    reader = PdfReader(sys.argv[1])
    pages = [norm(p.extract_text() or "") for p in reader.pages]
    print("PDF pages:", len(pages))

    # Страницы содержания узнаём по точечным заполнителям (......).
    # Последняя такая страница в начале документа — конец содержания.
    toc_end = -1
    for i, text in enumerate(pages[:8]):
        if re.search(r"\.{4,}", text):
            toc_end = i
    start = toc_end + 1
    if start >= len(pages):
        start = 0

    result = {}
    current = start
    for level, heading in OUTLINE:
        key = norm(heading)
        candidates = [key, key[:40], key[:28], key[:20]]
        found = None
        for cand in candidates:
            for i in range(current, len(pages)):
                if cand and cand in pages[i]:
                    found = i
                    break
            if found is not None:
                break
        if found is None:
            print("NOT FOUND:", heading)
            found = current
        result[heading] = found + 1
        current = found
        print(f"{found + 1:>3}  {heading}")

    with open(os.path.join(BASE, "toc_pages.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    print("written toc_pages.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
