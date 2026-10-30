#!/usr/bin/env python3
"""Постраничный поиск в ОБД «Мемориал» (obd-memorial.ru) с разбором серверной выдачи.

Пример:
  python3 obd_search.py --f Нестеренко --pb "T~Ставроп" --out res.json
Наблюдение 30.10.2026: при GET-запросе фильтр pb фактически игнорируется (счётчик не меняется),
поэтому надёжнее выгрузить всю выдачу по фамилии и фильтровать место локально (filter_obd.py).
"""
import argparse, json, re, sys, time, urllib.parse, urllib.request

BASE = "https://obd-memorial.ru/html/search.htm?"


def fetch(params):
    url = BASE + urllib.parse.urlencode(params, safe="~,")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (genealogy research)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return url, r.read().decode("utf-8", "replace")


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def parse(page):
    rows = []
    parts = re.split(r'<div id="(\d+)"\s+class="row search-result">', page)
    for rid, block in zip(parts[1::2], parts[2::2]):
        def col(name):
            m = re.search(r'class="search-result__col-' + name + r'">(.*?)</div>', block, re.S)
            return clean(m.group(1)) if m else ""
        doc = re.search(r'<img src="images/icons/[^"]+" title="([^"]*)"', block)
        rows.append({"id": rid, "name": col("name"), "birth": col("date-birth"), "date_out": col("date-out"),
                     "place": col("place"), "doc_type": doc.group(1) if doc else ""})
    total = re.search(r'search-navigation_text2">из (\d+)', page)
    return rows, int(total.group(1)) if total else 1


def main():
    ap = argparse.ArgumentParser()
    for k in ["f", "n", "s", "bd", "pb", "d", "lp"]:
        ap.add_argument("--" + k)
    ap.add_argument("--max-pages", type=int, default=30)
    ap.add_argument("--start-page", type=int, default=1)
    ap.add_argument("--delay", type=float, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    params = {k: getattr(a, k) for k in ["f", "n", "s", "bd", "pb", "d", "lp"] if getattr(a, k)}
    params["ps"] = "100"
    allrows, p, pages = [], a.start_page, a.start_page
    while p <= min(pages, a.max_pages):
        params["p"] = str(p)
        for attempt in range(4):
            try:
                url, html = fetch(params)
                rows, n = parse(html)
            except OSError as e:
                print("error", p, e, file=sys.stderr)
                rows, n = [], 0
            if rows:
                break
            time.sleep(30 * (attempt + 1))
        if not rows:
            print("no rows on page", p, file=sys.stderr)
            break
        pages = n
        if p == a.start_page:
            print("first url:", url, "pages:", pages, file=sys.stderr)
        allrows += rows
        p += 1
        time.sleep(a.delay)
    json.dump({"params": params, "pages": pages, "last_page": p - 1, "rows": allrows}, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(len(allrows), "rows; pages", pages)


if __name__ == "__main__":
    main()
