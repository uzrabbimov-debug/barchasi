# -*- coding: utf-8 -*-
"""DARVOZA: bazaga saqlangan kalit `.tex` javoblar jadvaliga mos keladimi.

PERM variantlar o'rnini almashtiradi va kalit harfini o'zgartiradi.
Agar `mock_test_items.answer_key` ga MANBA kaliti yozilsa, baza
bosilgan varaqaga ZID javob saqlaydi — bu eng xavfli nuqson turi,
chunki baza «haqiqat manbai» sifatida ishlatiladi.
"""
import re, io, os, sqlite3, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
DB = r"d:\soxb\testyangiloyiha\data\ai_ustoz.db"
R = r"d:\soxb\testyangiloyiha\mocktestlar"


def tex_kalitlari(p):
    t = io.open(p, encoding="utf-8").read()
    tail = t[t.index("JAVOBLAR KALITI"):]
    d = {}
    for hdr, row in re.findall(
            r"\\hline\s*(\\textbf\{\d+\}.*?)\\\\\s*\\hline\s*(.*?)\\\\", tail, re.S):
        nums = [int(x) for x in re.findall(r"\\textbf\{(\d+)\}", hdr)]
        d.update(dict(zip(nums, [x.strip() for x in row.split("&")])))
    return {n: v for n, v in d.items() if n <= 35}


c = sqlite3.connect(DB)
jami = 0
for mock_id, fan, slug in ((1, "matematika", "ms-m-01-poydevor"),
                           (2, "fizika", "ms-f-01-tayanch"),
                           (5, "fizika", "ms-f-02-zirva"),
                           (6, "matematika", "ms-m-02-choqqi")):
    tex = tex_kalitlari(os.path.join(R, fan, slug, slug + ".tex"))
    baza = {n: k for n, k in c.execute(
        "SELECT slot_no, answer_key FROM mock_test_items "
        "WHERE mock_id=? AND slot_no<=35", (mock_id,))}
    farq = [(n, tex[n], baza[n]) for n in sorted(tex)
            if n in baza and tex[n] != baza[n]]
    jami += len(farq)
    print(f"mock {mock_id} {slug:<20} pozitsiya={len(baza):>2}  ZID={len(farq)}")
    for n, a, b in farq:
        print(f"     {n:>3}-slot: .tex «{a}»,  bazada «{b}»")
print("\nJAMI ZID:", jami)
