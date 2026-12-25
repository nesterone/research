#!/usr/bin/env python3
"""Поиск в электронной «Книге Памяти Ставропольского края» (СКУНБ им. Лермонтова, книга-памяти.рф).

База содержит павших и пропавших без вести в 1941–1945 гг. (тома 1–10 печатного издания).
Пример: python3 -I kniga_pamyati.py Серов out.csv
"""
import csv, http.cookiejar, re, sys, time, urllib.parse, urllib.request

BASE = "http://xn----7sbbjyeivdy9a8l.xn--p1ai"  # книга-памяти.рф
# Без cookie сайт отдаёт первую страницу выдачи на любой /send/N/.
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return OPENER.open(req, timeout=60).read().decode("utf-8", "replace")
        except OSError:
            time.sleep(5 * (attempt + 1))
    raise SystemExit("failed: " + url)


def text(html):
    html = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def parse(html):
    rows = []
    for block in re.split(r'<div class="entity-prev ', html)[1:]:
        m = re.search(r'<div class="volume">Том (\d+)</div>.*?<a href="/entity/(\d+)">(.*?)</a></h2>(.*)', block, re.S)
        if not m:
            continue
        vol, eid, name, rest = m.groups()
        body = re.split(r"<ul|<div class=\"(?:pager|item-list|footer)", rest)[0]
        body = re.split(r" (?:1 2|‹|«) | © ", text(body))[0].strip()
        y = re.match(r"(?:\d\d\.\d\d\.)?(\d{4}) г\.", body)
        rows.append({"volume": vol, "name": text(name).strip(), "birth_year": y.group(1) if y else "",
                     "text": body, "url": BASE + "/entity/" + eid})
    return rows


def main():
    q, out = sys.argv[1], sys.argv[2]
    qq = urllib.parse.quote(q)
    first = get(f"{BASE}/send/1/{qq}")
    pages = max([1] + [int(x) for x in re.findall(r'href="/send/(\d+)/(?:' + re.escape(qq) + '|' + re.escape(q) + ')"', first)])
    rows = parse(first)
    for p in range(2, pages + 1):
        time.sleep(1.5)
        rows += parse(get(f"{BASE}/send/{p}/{qq}"))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["volume", "name", "birth_year", "text", "url"])
        w.writeheader()
        w.writerows(rows)
    print(q, pages, "pages,", len(rows), "rows ->", out)


if __name__ == "__main__":
    main()
