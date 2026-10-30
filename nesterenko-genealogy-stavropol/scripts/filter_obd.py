#!/usr/bin/env python3
"""Локальный отбор записей ОБД «Мемориал», связанных со Ставропольем.

Поле place в выдаче ОБД — место рождения (как записано). Совпадение по месту — только
наводка: оно не устанавливает родства. Пример:
  python3 -I filter_obd.py part1.json part2.json --out ../data/obd_nesterenko_stavropol.csv
"""
import argparse, csv, json, re

# Исторические и современные названия края, его городов и районов (1920–1940-е и позже).
STAV = re.compile(
    r"Ставроп|Орджоникидзевск\w* кр|Ворошиловск(?!ая обл)|Пятигорск|Кисловодск|Ессентук|Железновод|"
    r"Невинномыс|Георгиевск|Буденновск|Будённовск|Прикумск|Благодарн|Ипатов|Светлоград|Арзгир|Дивенск|"
    r"Апанасенков|Изобильн|Кочубеев|Курсав|Левокумск|Новоалександровск|Новоселицк|Степновск|Труновск|"
    r"Туркменск\w* р-н|Шпаковск|Грачевск|Нефтекумск|Минераловод|Предгорн|Медвеженск|Красногвардейск\w* р-н, с\. Красногвардейское|"
    r"Петровск\w* р-н, с\. Петровское|Александровск\w* р-н, с\. Александровское|Воронцово-Алекс|Андроповск|Моздок"
)
NOT_STAV = re.compile(r"Куйбышев|Самар|Ворошиловградск|Луганск|ССР|Полтавск|Ростовск")  # Ставрополь-на-Волге и Ворошиловград
BROAD = re.compile(r"Северо-Кавказск|Сев\.-Кавк|Терск")  # край/губерния шире Ставрополья


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows, seen = [], set()
    for path in a.inputs:
        for r in json.load(open(path, encoding="utf-8"))["rows"]:
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            rows.append(r)
    picked = []
    for r in rows:
        place = r["place"]
        if STAV.search(place) and not NOT_STAV.search(place):
            r["match"] = "stavropol"
        elif BROAD.search(place):
            r["match"] = "broad-north-caucasus"
        else:
            continue
        r["url"] = "https://obd-memorial.ru/html/info.htm?id=" + r["id"]
        picked.append(r)
    picked.sort(key=lambda r: (r["name"], r["birth"]))
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "name", "birth", "date_out", "place", "doc_type", "match", "url"])
        w.writeheader()
        w.writerows(picked)
    print(f"{len(rows)} unique records, {len(picked)} picked -> {a.out}")


if __name__ == "__main__":
    main()
