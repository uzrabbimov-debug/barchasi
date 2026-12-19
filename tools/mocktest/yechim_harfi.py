# -*- coding: utf-8 -*-
"""DARVOZA: yechim TANASIDAGI javob harfi sarlavha harfiga mos keladimi.

`kalit_mosligi.py` sarlavha ↔ javoblar jadvalini solishtiradi va PERM
qo'llangach ham 0 ZID beradi. Lekin yechim PROZASI bazadagi ESKI harfni
aytishda davom etishi mumkin:

    ### 2. (2,2 ball) — javob: **B) 80 sm**
    ... x_c = 0,8 m = 80 sm. Javob A.        <-- ZID

O'quvchi hisobni to'g'ri qilib, javob varaqasida noto'g'ri harfni
belgilaydi. Render xatosi yo'q, log toza — buni faqat shu darvoza
ushlaydi (§13-a F12 ning ko'r nuqtasi).
"""
import re, io, os, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
R = r"d:\soxb\testyangiloyiha\mocktestlar"

# Javobga ishora qiluvchi TOR kontekstlar. Yolg'iz «A» fizikada amper
# birligi ham, geometriyada nuqta belgisi ham bo'lishi mumkin.
KONTEKST = (
    re.compile(r"[Jj]avob:?\s*([A-D])\b"),
    re.compile(r"[Jj]avob:?[^.]{0,60}?\(([A-D])\)"),
    re.compile(r"[Kk]alit(?:i)?(?:\s+ham)?\s*([A-D])\b"),
)

BOLIM = re.compile(r"^###\s*(\d+)\..*?javob:\s*\*\*([A-F])\)", re.M)


def tekshir(yol, nom):
    t = io.open(yol, encoding="utf-8").read()
    bosh = list(BOLIM.finditer(t))
    yomon = []
    for i, m in enumerate(bosh):
        slot, harf = int(m.group(1)), m.group(2)
        if 33 <= slot <= 35:
            continue      # Y-2: «Javob: a)» band belgisi

        tana = t[m.end():bosh[i + 1].start() if i + 1 < len(bosh) else len(t)]
        for pat in KONTEKST:
            for k in pat.finditer(tana):
                if k.group(1) != harf:
                    yomon.append((slot, harf, k.group(1), k.group(0).strip()))
                    break
            else:
                continue
            break
    print(f"{nom:<20} bo'limlar={len(bosh):>2}  ZID={len(yomon)}")
    for slot, kutilgan, topilgan, matn in yomon:
        print(f"    {slot:>3}-topshiriq: sarlavha «{kutilgan}», "
              f"tanada «{topilgan}»  ({matn})")
    return len(yomon)


if __name__ == "__main__":
    jami = 0
    for fan, slug in [("fizika", "ms-f-01-tayanch"), ("fizika", "ms-f-02-zirva"),
                      ("matematika", "ms-m-01-poydevor"),
                      ("matematika", "ms-m-02-choqqi")]:
        p = os.path.join(R, fan, slug, slug + "-yechim.md")
        if os.path.exists(p):
            jami += tekshir(p, slug)
    print("\nJAMI ZID:", jami)
