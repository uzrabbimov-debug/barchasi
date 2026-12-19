# -*- coding: utf-8 -*-
"""DARVOZA: `-yechim.md` kalitlari `.tex` javoblar jadvaliga mos keladimi.

MS-F-01 da PERM faqat `.tex` ga qo'llangani uchun variant fayli «javob C»
derdi, PDF jadvali esa «A» — 4 ta topshiriqda. Render xatosi bo'lmaydi,
shuning uchun faqat dasturiy darvoza ushlaydi.
"""
import re, io, os, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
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


def md_kalitlari(p):
    t = io.open(p, encoding="utf-8").read()
    return {int(n): k for n, k in
            re.findall(r"^###\s*(\d+)\..*?javob:\s*\*\*([A-F])\)", t, re.M)
            if int(n) <= 35}


def _norm(x):
    """LaTeX/markdown bezaklarini olib, matnni solishtirishga tayyorlaydi.

    Yunon harflari ikkala tomonda ham olib tashlanadi: `.tex` da ular
    makros (`\\upsilon`), `.md` da esa Unicode belgi (υ) — bu MAZMUNIY
    farq emas, faqat yozuv shakli.
    """
    x = re.sub(r"\\[a-zA-Z]+|[{}$\\\s,]", "", x)
    x = re.sub(r"[Ͱ-Ͽἀ-῿]", "", x)
    return x.replace("dfrac", "frac")


def tex_javob_matni(p):
    """Har bir Y-1 topshirig'ining KALIT ostidagi variant MATNI."""
    t = io.open(p, encoding="utf-8").read()
    kal = tex_kalitlari(p)
    out = {}
    for n, harf in kal.items():
        if n > 32:
            continue
        m = re.search(r"\\topshiriq\{%d\}.*?(?=\\topshiriq\{|\\section)" % n,
                      t, re.S)
        if not m:
            continue
        v = _vv_ajrat(m.group(0))
        if harf in v:
            out[n] = _norm(v[harf])
    return out


def _vv_ajrat(blok):
    r"""`\vv{A}{...}` larni ichma-ich qavslarni hisobga olib ajratadi.

    Sodda `\{(.*?)\}` yaramaydi: variant matni `{$\sqrt{3}$}` kabi
    ichki qavsga ega va regex birinchi `}` da to'xtaydi.
    """
    out = {}
    i = 0
    while True:
        j = blok.find(r"\vv{", i)
        if j < 0:
            return out
        harf = blok[j + 4]
        k = blok.index("{", j + 5) + 1
        depth, boshi = 1, k
        while k < len(blok) and depth:
            if blok[k] == "{":
                depth += 1
            elif blok[k] == "}":
                depth -= 1
            k += 1
        out[harf] = blok[boshi:k - 1]
        i = k


def md_javob_matni(p):
    t = io.open(p, encoding="utf-8").read()
    return {int(n): _norm(v) for n, v in
            re.findall(r"^###\s*(\d+)\..*?javob:\s*\*\*[A-F]\)\s*(.*?)\*\*",
                       t, re.M)
            if int(n) <= 32}


yomon = 0
for fan, slug in [("fizika", "ms-f-01-tayanch"), ("fizika", "ms-f-02-zirva"),
                  ("matematika", "ms-m-01-poydevor"), ("matematika", "ms-m-02-choqqi")]:
    d = os.path.join(R, fan, slug)
    a = tex_kalitlari(os.path.join(d, slug + ".tex"))
    b = md_kalitlari(os.path.join(d, slug + "-yechim.md"))
    farq = [(n, a[n], b[n]) for n in sorted(a) if n in b and a[n] != b[n]]
    yoq = sorted(set(a) - set(b))
    yomon += len(farq)
    # Harflar mos bo'lishi YETARLI EMAS: PERM kalit harfiga qo'llanib,
    # variantlar ro'yxatiga qo'llanmasa, harflar bir xil qoladi, lekin
    # shu harf ostidagi JAVOB boshqa bo'ladi (MS-M-02 da 9 ta joyda).
    ta = tex_javob_matni(os.path.join(d, slug + ".tex"))
    mb = md_javob_matni(os.path.join(d, slug + "-yechim.md"))
    mfarq = [(n, ta[n], mb[n]) for n in sorted(ta)
             if n in mb and ta[n] and mb[n] and ta[n] != mb[n]]
    yomon += len(mfarq)
    print(f"{slug:<20} tex={len(a):>2} md={len(b):>2}  HARF ZID: {farq or 'yoq'}"
          f"  md-da-yoq: {yoq or '-'}")
    print(f"{'':<20} matn solishtirildi: {len(set(ta) & set(mb)):>2}  "
          f"MATN ZID: {len(mfarq)}")
    for n, x, y in mfarq[:6]:
        print(f"      {n:>3}-topshiriq: tex «{x[:26]}»  md «{y[:26]}»")
print("\nJAMI ZID:", yomon)
