#!/usr/bin/env python3
"""Выборка фамилии из сводной базы «ГАСК ФАМИЛИИ» (Excel, лист «БАЗА») в CSV.

Пример: python3 -I gask_filter.py gask.xlsx естеренк out.csv
"""
import csv, sys
import openpyxl

src, needle, out = sys.argv[1], sys.argv[2].lower(), sys.argv[3]
ws = openpyxl.load_workbook(src, read_only=True)["БАЗА"]
rows = ws.iter_rows(values_only=True)
header = next(rows)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["surname", "first_name", "patronymic", "place", "year_from", "year_to", "source_type"])
    n = 0
    for r in rows:
        if r[0] and needle in str(r[0]).lower():
            w.writerow(r[:7]); n += 1
print(n, "rows ->", out)
