# -*- coding: utf-8 -*-
"""Gradus yozuvi burchak yoyi ustiga tushib qolishini topadi va tuzatadi.

Muammo: `\\lb{V}{dx,dy}{$64^{\\circ}$}` yozuvi uchdan juda yaqin
qo'yilgan --- yozuvning oq foni yoyni o'chirib yuboradi, burchak
belgisi ko'rinmay qoladi. Qo'shni burchakning yozuvi bilan ustma-ust
tushib qolishi ham mumkin.

Yechim --- yozuvni QO'LDA emas, burchak bissektrisasi bo'ylab qo'yish:

* `\\burP{X}{V}{Y}` + `\\lb{V}{..}{$a^{\\circ}$}`
      -> `\\burL{X}{V}{Y}{$a^{\\circ}$}`  (TikZ o'zi bissektrisaga qo'yadi)
* `\\bur{V}{a}{b}{r}` + `\\lb{V}{..}{$a^{\\circ}$}`
      -> `\\lb{V}{{(a+b)/2}:{r+0.28}}{...}`  (qutb koordinatasi)

Qolgan holatlarda yozuv yo'nalishi saqlanib, yoydan tashqariga suriladi.

    python idc_burchak_yozuv.py            -- faqat hisobot
    python idc_burchak_yozuv.py --tuzat    -- fayllarni tuzatadi
"""
from __future__ import annotations

import glob
import io
import math
import os
import re
import sys

KAT = "d:/soxb/testyangiloyiha/oquv_materiallari/matematika"
R_BURP = 0.52      # \burP: angle radius=5.2mm
R_TBUR = 0.30      # to'g'ri burchak belgisi
BOSHLIQ = 0.26     # yoydan keyin kamida shuncha bo'sh joy
QUTB = 0.28        # bissektrisa bo'ylab yoydan keyingi masofa

GRADUS = re.compile("|".join([
    re.escape(x) for x in
    ["\\circ", "\\alpha", "\\beta", "\\gamma", "\\varphi", "\\delta",
     "\\theta", "\\omega", "\\phi", "\\psi", "\\lambda", "\\mu"]]))


def arglar(s, i, n):
    """i-pozitsiyadan boshlab n ta {..} argument va oxirgi indeks."""
    res = []
    while len(res) < n:
        while i < len(s) and s[i] in " \t\r\n%":
            i += 1
        if i >= len(s) or s[i] != "{":
            return None, i
        d, j = 1, i + 1
        while j < len(s) and d:
            if s[j] == "{":
                d += 1
            elif s[j] == "}":
                d -= 1
            j += 1
        res.append(s[i + 1:j - 1])
        i = j
    return res, i


def bloklar(s):
    """(nom, boshi, oxiri) --- har masala va har makros alohida blok."""
    nuqta = []
    for m in re.finditer(r"\\masala\{(\d+)\}", s):
        nuqta.append(("masala %s" % m.group(1), m.end()))
    for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}", s):
        nuqta.append(("makros %s" % m.group(1), m.end()))
    nuqta.sort(key=lambda x: x[1])
    for k, (nom, b) in enumerate(nuqta):
        e = nuqta[k + 1][1] if k + 1 < len(nuqta) else len(s)
        yield nom, b, e


def _son(x):
    try:
        return float(x.strip())
    except (ValueError, AttributeError):
        return None


def yoylar(t):
    """(burp, burm) --- pic yoylari va qo'lda chizilgan yoylar."""
    burp, burm = [], []
    for m in re.finditer(r"\\burP(?![A-Za-z])", t):
        a, j = arglar(t, m.end(), 3)
        if a:
            burp.append((a[1].strip(), a[0].strip(), a[2].strip(),
                         m.start(), j))
    for m in re.finditer(r"\\bur(?![A-Za-z])", t):
        a, j = arglar(t, m.end(), 4)
        if not a:
            continue
        a1, a2, r = _son(a[1]), _son(a[2]), _son(a[3])
        burm.append((a[0].strip(), a1, a2, r if r is not None else R_BURP))
    for m in re.finditer(r"\\tbur(?![A-Za-z])", t):
        a, _ = arglar(t, m.end(), 3)
        if a:
            burm.append((a[0].strip(), None, None, R_TBUR))
    return burp, burm


def radiuslar(burp, burm):
    """{uch: eng katta yoy radiusi}"""
    r = {}
    for uch, *_ in burp:
        r[uch] = max(r.get(uch, 0.0), R_BURP)
    for uch, _a1, _a2, rad in burm:
        r[uch] = max(r.get(uch, 0.0), rad)
    return r


def yozuvlar(t):
    """[(uch, dx, dy, matn, boshi, oxiri, tur)] --- \\lb va \\node[belgi]."""
    res = []
    for m in re.finditer(r"\\lb(?![A-Za-z])", t):
        a, j = arglar(t, m.end(), 3)
        if not a:
            continue
        p = a[1].strip()
        if ":" in p:                       # qutb koordinatasi: burchak:masofa
            bur, _, mas = p.partition(":")
            bur, mas = _son(bur.strip("{} ")), _son(mas.strip("{} "))
            if bur is None or mas is None:
                continue
            dx = mas * math.cos(math.radians(bur))
            dy = mas * math.sin(math.radians(bur))
        else:
            try:
                dx, dy = [float(x) for x in p.split(",")]
            except ValueError:
                continue
        res.append((a[0].strip(), dx, dy, a[2], m.start(), j, "lb"))
    for m in re.finditer(
            r"\\node\[belgi\]\s*at\s*\(\$\(([A-Za-z]+)\)\+"
            r"\(([-0-9.]+),([-0-9.]+)\)\$\)", t):
        a, j = arglar(t, m.end(), 1)
        if not a:
            continue
        res.append((m.group(1), float(m.group(2)), float(m.group(3)),
                    a[0], m.start(), j, "node"))
    return res


def _yaqin(m1, m2):
    """Ikki burchak orasidagi eng kichik farq (gradus)."""
    return abs((m1 - m2 + 180) % 360 - 180)


def tuzat_matn(s):
    """(yangi_matn, ro'yxat) --- ro'yxat bo'sh bo'lsa fayl toza."""
    ozgarish = []            # (boshi, oxiri, yangi_kod, nom, uch, izoh)
    for nom, b, e in bloklar(s):
        t = s[b:e]
        burp, burm = yoylar(t)
        rad = radiuslar(burp, burm)
        yoz = yozuvlar(t)
        band = set()          # ishlatilgan yozuvlar (boshlanish indeksi)

        # 1) pic yoyi + bitta gradus yozuvi -> \burL (TikZ bissektrisaga qo'yadi)
        for uch, x1, y1, pb, pe in burp:
            shu = [z for z in yoz
                   if z[0] == uch and GRADUS.search(z[3])
                   and z[4] not in band]
            n_yoy = sum(1 for u, *_ in burp if u == uch)
            if len(shu) != 1 or n_yoy != 1:
                continue
            z = shu[0]
            band.add(z[4])
            ozgarish.append((b + pb, b + pe,
                             "\\burL{%s}{%s}{%s}{%s}" % (x1, uch, y1, z[3]),
                             nom, uch, "burL"))
            ozgarish.append((b + z[4], b + z[5], "", nom, uch, "yozuv olindi"))

        # 2) qo'lda chizilgan yoy -> yozuvni bissektrisa bo'ylab qo'yamiz
        for uch, a1, a2, r in burm:
            if a1 is None or a2 is None:
                continue
            orta = (a1 + a2) / 2.0
            nomzod = [z for z in yoz
                      if z[0] == uch and GRADUS.search(z[3])
                      and z[4] not in band]
            if not nomzod:
                continue
            z = min(nomzod, key=lambda z: _yaqin(
                math.degrees(math.atan2(z[2], z[1])), orta))
            yon = math.degrees(math.atan2(z[2], z[1]))
            if _yaqin(yon, orta) > 75:
                continue
            d = math.hypot(z[1], z[2])
            kerak = r + BOSHLIQ
            if d >= kerak - 0.015 and _yaqin(yon, orta) < 22:
                band.add(z[4])
                continue
            band.add(z[4])
            kod = "\\lb{%s}{%.1f:%.2f}{%s}" % (uch, orta, r + QUTB, z[3])
            if z[6] == "node":
                kod = ("\\node[belgi] at ($(%s)+(%.1f:%.2f)$) {%s}"
                       % (uch, orta, r + QUTB, z[3]))
            ozgarish.append((b + z[4], b + z[5], kod, nom, uch,
                             "bissektrisa"))

        # 3) qolganlari: yo'nalishni saqlab, yoydan tashqariga suramiz
        for uch, dx, dy, matn, lb, le, tur in yoz:
            if lb in band or uch not in rad or not GRADUS.search(matn):
                continue
            d = math.hypot(dx, dy)
            kerak = rad[uch] + BOSHLIQ
            if d >= kerak - 0.015 or d < 0.01:
                continue
            k = kerak / d
            nx, ny = round(dx * k, 2), round(dy * k, 2)
            kod = ("\\lb{%s}{%s,%s}{%s}" % (uch, nx, ny, matn)
                   if tur == "lb" else
                   "\\node[belgi] at ($(%s)+(%s,%s)$) {%s}"
                   % (uch, nx, ny, matn))
            ozgarish.append((b + lb, b + le, kod, nom, uch, "surildi"))

    ozgarish.sort(key=lambda x: x[0])
    qism, oxir = [], 0
    for bb, ee, kod, *_ in ozgarish:
        if bb < oxir:                       # ustma-ust tushgan almashtirish
            continue
        qism.append(s[oxir:bb])
        qism.append(kod)
        oxir = ee
    qism.append(s[oxir:])
    return "".join(qism), ozgarish


def main():
    tuzat = "--tuzat" in sys.argv
    fayllar = sorted(
        glob.glob(os.path.join(KAT, "IDC_geometriya_*-mavzu_asl.tex")),
        key=lambda p: int(re.search(r"_(\d+)-mavzu", p).group(1)))
    jami = 0
    for f in fayllar:
        s = io.open(f, encoding="utf-8").read()
        yangi, ozg = tuzat_matn(s)
        jami += len(ozg)
        print("%-34s %4d ta o'zgarish" % (os.path.basename(f), len(ozg)))
        for _b, _e, _k, nom, uch, izoh in ozg[:2]:
            print("      %-12s uch %-3s %s" % (nom, uch, izoh))
        if tuzat and ozg:
            io.open(f, "w", encoding="utf-8").write(yangi)
    print("JAMI:", jami, "(tuzatildi)" if tuzat else "(faqat hisobot)")


if __name__ == "__main__":
    main()
