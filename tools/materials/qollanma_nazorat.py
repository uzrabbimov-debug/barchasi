# -*- coding: utf-8 -*-
"""`qollanma.py` chiqargan hujjatlarni nuqson sinflari bo'yicha tekshiradi.

Bu sinflarning HAMMASI 09-qism bosma nusxasida mutaxassis qo'lda
belgilagan xatolardan kelib chiqqan. Ularning umumiy xossasi: xelatex
XATO BERMAYDI, hujjat chiroyli teriladi -- nuqson faqat MAZMUNDA.

    python tools/materials/qollanma_nazorat.py                 # hammasi
    python tools/materials/qollanma_nazorat.py 267 --qism 240  # bittasi

Chiqish kodi: nuqson topilsa 1.
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
import sys
from pathlib import Path

# Windows konsoli cp1251: `²` yoki yunon harfi chiqarilganda skript
# UnicodeEncodeError bilan tushib qolardi -- nuqsonni ko'rsatishga
# urinib, hisobotning o'zini yo'q qilardi.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIQISH = ILDIZ / "oquv_materiallari"

HARF = re.compile(r"([A-D])\)\s*(.*?)(?=\s*(?:&|\\\\|\\end\{tabular\}))", re.S)
CHIZMAGA = re.compile(r"\brasm(da|dagi|ga)\b|\bchizma(da|dagi)\b|"
                      r"\b[A-Z] nuqtada\b", re.I)

# ── Ko'chirma nuqsonlari (2026-09-04 ko'rigidan) ─────────────────
# Hammasi bir xil xossaga ega: xelatex XATO BERMAYDI.

# Nazorat belgilari. `heredoc` orqali yozilgan migratsiya bitta
# qochirish darajasini yeb qo'yganda `\alpha` -> `\a` = BELL bo'ladi.
# Varaqda «lpha» bo'lib chiqadi, bazada esa ko'rinmaydi.
NAZORAT_BELGI = re.compile(r"[\x07\x08\x09\x0b\x0c]")

# Lotincha yozilgan yunon harfi. Nurlanish nomlari (`alfa-zarra`,
# `gamma kvant`) HARF emas -- ular chetlanadi.
APOS = "'‘’ʻ"
YUNON_NOMI = re.compile(
    r"(?<![\\0-9A-Za-z%s])(alfa|beta|gamma|delta|epsilon|teta|lambda|mu|nyu|"
    r"pi|ro|rho|sigma|tau|fi|phi|psi|omega)(?![0-9A-Za-z%s])" % (APOS, APOS))
# `alfa`, `beta`, `gamma` -- HAM harf, HAM nurlanish turi. Ular faqat
# O'ZGARUVCHI alomati bo'lganda nuqson hisoblanadi: yonida `=`, qavs,
# amal belgisi turishi yoki «burchak» so'zi kelishi kerak. Alomatsiz
# nom («alfa-zarra», «bitta alfa va bitta beta yemirilishi») -- to'g'ri
# yozuv. Bu qoida `migrations/yunon_harfini_tiklash.py` dagi bilan
# BIR XIL bo'lishi shart: aks holda nazorat migratsiya ataylab
# tegmagan joyni nuqson deb ko'rsatadi.
IKKI_MANOLI = {"alfa", "beta", "gamma"}
YUNON_NURLANISH = re.compile(
    r"^\s*[-~–]?\s*(zarra|kvant|nurlan|nurli|nur\b|yemir|yemr|radioakt|"
    r"parchalan|plyus|minus)", re.I)
# «bitta alfa va bitta beta yemirilishi» -- sanoq a'zolari orasida
# «bitta», «ikkita», «2 ta» kabi so'zlar turishi mumkin.
YUNON_SANOQ = re.compile(
    r"^\s*(?:,|\s+va\b)\s*(?:bitta\s+|ikkita\s+|\d+\s*ta\s+)?"
    r"(?:alfa|beta|gamma)", re.I)
YUNON_YORLIQ = re.compile(r"[A-E]\)\s*$")
YUNON_BURCHAK_KEYIN = re.compile(r"^\s*(?:necha\s+|qanday\s+)?"
                                 r"(burchak|gradus|daraja)", re.I)
YUNON_BURCHAK_OLDIN = re.compile(r"(burchak\w*|burchagi|burchakka)\s*$", re.I)
YUNON_OLDIN_BELGI = "=(,;·+*/[{^_"
YUNON_KEYIN_BELGI = "=(),;·+*/]}^_"


def _yunon_ozgaruvchi(matn: str, i: int, j: int) -> bool:
    """`alfa` shu yerda KATTALIKMI (harf kerak) yoki nurlanish nomimi."""
    oldin, keyin = matn[max(0, i - 26):i], matn[j:j + 80]
    # «alfa, beta, gamma radioaktiv nurlanish» -- nurlanish so'zi faqat
    # SANOQ oxirida turadi. Vergulga qarab to'xtasak, birinchi ikkitasi
    # o'zgaruvchidek ko'rinadi.
    qoldiq = keyin
    while True:
        m = YUNON_SANOQ.match(qoldiq)
        if not m:
            break
        qoldiq = qoldiq[m.end():]
    if YUNON_NURLANISH.match(qoldiq):
        return False
    keyin = keyin[:26]
    if YUNON_YORLIQ.search(oldin):
        return False
    if YUNON_BURCHAK_KEYIN.match(keyin) or YUNON_BURCHAK_OLDIN.search(oldin):
        return True
    o, k = oldin.rstrip(), keyin.lstrip()
    if o and o[-1] in YUNON_OLDIN_BELGI:
        return True
    if k and k[0] in YUNON_KEYIN_BELGI:
        return True
    return bool(re.search(r"[-−]\s$", oldin) or re.match(r"\s[-−]\s", keyin))
# `$` yunon nomining o'rtasidan kesib o'tgan: `rh$o_{2}$`, `ep$s_{0}$`.
YUNON_PARCHA = re.compile(r"(?:rh\$o|ep\$s|omeg\$a|lambd\$a|sigm\$a|alf\$a|"
                          r"gamm\$a|delt\$a)")

# Variantdagi qisqartma. `$TJY$` math rejimida `T·J·Y` ko'paytmasidek
# terilib chiqadi -- o'quvchi uni formula deb o'qiydi.
QISQARTMA = re.compile(r"(?<![A-Za-z])TJ[YB](?![A-Za-z])")

# Tushib qolgan ko'rsatkich. Faqat IKKI ANIQ holat: birlik maxraji
# (`m/s2`) va harfga yopishgan harf (`mv2`). `F1=F2` -- indeks,
# `(P2)` -- TikZ nuqtasi; ular bu naqshga tushmaydi.
BIRLIK_MAXRAJ = re.compile(
    r"/\s*(?:mm|cm|sm|km|dm|m|s|min|soat|kun|yil|g|kg|mg|N|J|W|A|V|C|K)"
    r"[23](?![0-9}])")
FORMULA_DARAJA = re.compile(
    r"(?<![_^{0-9])(?<=[A-Za-zα-ω])[A-Za-zα-ω][23]"
    r"(?![0-9}])")
# Yunon nomi + raqam: `nu2` -- indeks tushib qolgan (N-040).
# `migrations/yunon_harfini_tiklash.py` dagi `INDEKSLI` bilan BIR
# XIL bo'lishi shart, aks holda tekshiruv migratsiya ataylab
# qoldirgan joyni «nuqson» deb ko'rsatadi.
YUNON_INDEKS_NOMI = ("lambda", "epsilon", "omega", "sigma", "gamma",
                     "delta", "alfa", "beta", "teta", "rho", "phi", "psi",
                     "tau", "nyu", "eta", "mu", "nu", "pi", "ro", "fi")
YUNON_INDEKSSIZ = re.compile(
    r"(?<![\\0-9A-Za-z'‘’ʻ])(?:%s)\d{1,2}(?![0-9A-Za-z])"
    % "|".join(sorted(YUNON_INDEKS_NOMI, key=len, reverse=True)))
# `dv1` -- Δv₁. `dm3` (detsimetr kub) va `dt` (differensial)
# ataylab tashqarida: migratsiyada ham shunday.
DELTA_INDEKSSIZ = re.compile(r"(?<![\\/0-9A-Za-z])d[xvE]\d(?![0-9A-Za-z])")
DARAJA_ISTISNO = re.compile(
    r"(?:sin|cos|tg|ctg|tan|cot|sh|ch|th|log|ln|lg|exp|max|min|const)$", re.I)
KIMYO = {"O2", "O3", "N2", "H2", "CO2", "SO2", "SO3", "NO2", "N2O", "Cl2",
         "CH4", "C2H2", "C2H4", "C2H6", "H2O", "H2S", "NH3", "He3", "C6H6"}

# Bo'linib ketgan ilmiy yozuv: `10⁻$^{1}^{2}$`, `10$^{1}$⁹`,
# `10⁻³$^{1}$`. Yonma-yon turgan ikki ko'rsatkich LaTeX uchun
# «Double superscript» xatosi -- satr umuman terilmaydi.
# Naqsh `^{..}` bilan `$`/yuqori registr raqamlari orasidagi
# BARCHA tutashuvlarni qamraydi.
# Ko'chirma buzilishi: har harf O'ZINING takroriga aylanib, so'zning
# qolgan harflari yo'qolgan -- `kg`->`kkkk`, `MPa`->`MMMMMM`,
# `sin`->`ssssss`, `mol`->`mmmmmm`. Bir harfning to'rt va undan ortiq
# takrori na o'zbekchada, na LaTeX da uchraydi; rim raqami `III` esa
# uchtadan oshmaydi, shuning uchun `{3,}` chegara xavfsiz.
KOCHIRMA_BUZUQ = re.compile(r"([A-Za-zА-Яа-я])\1{3,}")

KORS_ZANJIR = re.compile(
    r"\^\{[-+]?\d{1,4}\}\$*(?:\^\{|[⁰¹²³⁴⁵⁶⁷⁸⁹])"
    r"|[⁰¹²³⁴⁵⁶⁷⁸⁹]\$*\^\{[-+]?\d{1,4}\}")

# Ikki birlik orasida BO'SHLIQ -- tushib qolgan `/` alomati.
# `N∙s kg` aslida `N∙s/kg`. Eng xavfli sinf: LaTeX xato bermaydi,
# javob esa topilmaydi, chunki kattalikning o'zi boshqa.
#
# QATOR UZILISHI bo'shliq SANALMAYDI (`[^\S\n]`, ya'ni `\n` dan boshqa
# bo'shliq). Yechim matni ko'p qatorli: 37170 da `... = 5·m·L` qatori
# tugaydi, keyingi qator `m = 20 kg` bilan boshlanadi -- bu bitta
# birlik emas, ikki alohida qator. Butun bazada qoida 5 marta ishlagan
# edi va BESHTASI HAM shu holat (24743, 37170, 38855, 39181, 39821);
# bitta ham haqiqiy `N∙s kg` topilmagan. Birlik esa bir qatorda
# yoziladi, shuning uchun toraytirish hech narsa yo'qotmaydi
# (o'lchandi, 06.09.2026).
BIRLIK_BOSHLIQ = re.compile(
    r"(?<![A-Za-z])((?:N|J|W|Pa|V|A|C|K|T|Wb|F|Om|kg|g|m|s|mol)"
    r"\s*(?:\\cdot|[∙·*])\s*[A-Za-z]{1,4})"
    r"[^\S\n]+(kg|mol|s|m|K|A|N|J)(?![A-Za-z])")


def sodda(s: str) -> str:
    s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", s or "")
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = re.sub(r"[${}\\]", "", s)
    return s.replace("{,}", ",").replace(" ", "").strip().rstrip(".").lower()


def nuqsonlar(r: sqlite3.Row) -> list[str]:
    """Bitta savolning nuqsonlari."""
    matn = r["latex_body"] or ""
    top = []

    # 1) TO'QILGAN savol. Misol turi shablonidan yozilgan, haqiqiy
    #    manbadan emas. 09-qismda mutaxassis belgilagan xatolarning
    #    hammasi shularga tushgan edi.
    manba = f"{r['source_book'] or ''} {r['source_pdf'] or ''}".lower()
    if "muallif" in manba:
        top.append("to'qilgan savol (Muallif - shablon asosida)")

    # 2) Hujjat variantlari `options_json` bilan ZID. Bosma varaqda
    #    kalit BOSHQA variantni ko'rsatadi -- eng og'ir nuqson.
    try:
        oj = json.loads(r["options_json"] or "{}")
    except Exception:
        oj = {}
    body = dict(HARF.findall(matn))
    if isinstance(oj, dict) and len(oj) == 4 and len(body) == 4:
        b = {h: sodda(body.get(h)) for h in "ABCD"}
        o = {h: sodda(oj.get(h)) for h in "ABCD"}
        if "" not in b.values() and "" not in o.values():
            if sorted(b.values()) == sorted(o.values()) and b != o:
                top.append("variantlar tartibi options_json bilan zid")

    # 3) Chizmaga ishora bor, chizma yo'q
    if CHIZMAGA.search(matn) and not r["figure_kind"] and "tikz" not in matn:
        top.append("chizmaga ishora bor, chizma yo'q")

    # 4) Yozuv standarti
    if re.search(r"\d\s*\^\{0\}(?![0-9!])", matn):
        top.append("burchak ^{0} (nolinchi daraja) -- ^{\\circ} kerak")
    # HARORAT gradusi -- normal yozuv; «daraja» faqat BURCHAK uchun
    # talab qilinadi. Isish/sovish so'zlari ham harorat konteksti.
    if re.search(r"\bgradus", matn) and not re.search(
            r"harorat|temperat|C\b|isi[ydt]|sovi[ydt]|qiz[iy]", matn, re.I):
        top.append("burchakda «gradus» so'zi -- «daraja» kerak")
    if re.search(r"(?:m|km|rad|s)/(?:s|min|soat)\$\d\$", matn):
        top.append("ko'rsatkich yo'q (m/s$2$)")
    if re.search(r"\$\s*\d+\s+(?:m|km|kg|s|kun|yil|ta|marta)\s*\$", matn):
        top.append("birlik matematika ichida ($22 m$)")
    # `X.B.S` (qisqartma) va `mm.Hg`, `J/(kmol.K)` (birlik) jumla
    # chegarasi EMAS -- ular bo'shliq talab qilmaydi. Nuqtadan keyingi
    # BIRLIK belgisi lookahead bilan chetlanadi: `mm.Hg` o'tadi, lekin
    # `mm.Birinchi` (haqiqiy nuqson) tutiladi.
    if re.search(r"(?<![A-Z])[a-z\u02bb'\u2019]{2,}[.!?]"
                 r"(?!(?:Hg|K|C|N|J|W|A|V|S|Pa|ust)(?![a-z]))"
                 r"[A-Z\u0130]", matn):
        top.append("tinish belgisidan keyin bo'shliq yo'q")

    # 5) Variantga begona matn (kitob nomi, kanal) yopishgan
    if re.search(r"kitobi \$?\d|@[A-Za-z_]{4,}", matn[matn.find("A)"):]
                 if "A)" in matn else ""):
        top.append("variantga begona matn (kitob/kanal nomi) yopishgan")

    # 6) Ko'chirma nuqsonlari
    try:
        fizika = r["subject_id"] == 4
    except (IndexError, KeyError):
        fizika = True
    top.extend(kochirma_nuqsonlari(matn, fizika))

    # 7) Chizma geometriyasi
    top.extend(chizma_nuqsonlari(matn))
    return top


def kochirma_nuqsonlari(matn: str, fizika: bool = True) -> list[str]:
    """Matn ichidagi ko'chirma nuqsonlari. Hammasi xelatexdan o'tadi.

    `fizika` -- ba'zi tekshiruvlar faqat fizikaga tegishli. Masalan
    `a2` fizikada tezlanish kvadrati, MATEMATIKADA esa a₂ (ketma-ketlik
    hadi). Matematikada bu tekshiruv 36 ta yolg'on signal bergan edi.
    """
    top = []
    if NAZORAT_BELGI.search(matn):
        top.append("nazorat belgisi (\\x07 kabi) -- buzilgan LaTeX buyrug'i")
    if YUNON_PARCHA.search(matn):
        top.append("`$` yunon nomini kesib o'tgan (rh$o_{2} kabi)")
    m = YUNON_INDEKSSIZ.search(matn)
    if m:
        top.append("yunon harfi indekssiz («%s») -- ν₂ bo'lishi kerak"
                   % m.group(0))
    m = DELTA_INDEKSSIZ.search(matn)
    if m:
        top.append("Δ o'rniga lotincha `d` («%s»)" % m.group(0))
    if QISQARTMA.search(matn):
        top.append("variantda qisqartma (TJY) -- to'liq yozilsin")
    for m in YUNON_NOMI.finditer(matn):
        nom = m.group(1)
        if nom in IKKI_MANOLI and not _yunon_ozgaruvchi(matn, m.start(),
                                                        m.end()):
            continue
        top.append("yunon harfi lotincha: «%s»" % nom)
        break
    if BIRLIK_MAXRAJ.search(matn):
        top.append("ko'rsatkich yo'q, birlik maxraji (m/s2)")
    m = KORS_ZANJIR.search(matn)
    if m:
        top.append("ko'rsatkich bo'linib ketgan («%s»)" % m.group(0))
    m = KOCHIRMA_BUZUQ.search(matn)
    if m:
        top.append("ko'chirma buzilgan, harf takrorlangan («%s»)"
                   % m.group(0))
    for m in (FORMULA_DARAJA.finditer(matn) if fizika else ()):
        if DARAJA_ISTISNO.search(matn[max(0, m.start() - 8):m.start() + 1]):
            continue
        a = m.start()
        while a > 0 and matn[a - 1].isalnum():
            a -= 1
        # LaTeX BUYRUG'I emasligi tekshiriladi. `$\cdot$2` da qoida
        # `t2` ni ko'radi (`cdo`+`t`+`2`) va ko'rsatkich yo'qolgan deb
        # o'ylaydi. Buyruq nomi harfdan iborat, oldida `\` turadi --
        # shu belgi yetarli (2026-09-05).
        if a and matn[a - 1] == "\\":
            continue
        if re.match(r"[A-Za-z0-9]+", matn[a:]).group(0) in KIMYO:
            continue
        top.append("ko'rsatkich yo'q, formulada («%s»)" % m.group(0))
        break
    m = BIRLIK_BOSHLIQ.search(matn)
    if m:
        top.append("birlikda bo'shliq -- tushib qolgan `/` («%s %s»)"
                   % (m.group(1), m.group(2)))
    return top


# ── Chizma geometriyasi ──────────────────────────────────────────
# 29-bo'lim ko'rigida ikki nuqson chiqdi (N-014, N-015): g'altakdan
# osilgan yuk qiya tekislikka TEGIB turardi, ip esa g'altakka yetib
# bormasdi. Ikkalasi ham masala shartini buzadi -- tegib turgan
# jismga tayanch reaksiyasi qo'shiladi, ulanmagan ip esa kuch
# uzatmaydi. xelatex bunday chizmani xatosiz teradi.
SCOPE_BOSH = re.compile(r"\\begin\{scope\}\s*(\[[^\]]*\])?")
SCOPE_OXIR = re.compile(r"\\end\{scope\}")
SILJISH = re.compile(r"shift\s*=\s*\{?\s*\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)")
BURILISH = re.compile(r"rotate\s*=\s*(-?[\d.]+)")
MIQYOS = re.compile(r"(?<![a-z])scale\s*=\s*(-?[\d.]+)")

SON = r"-?\d+(?:\.\d+)?"
NUQTA = re.compile(r"\(\s*(%s)\s*,\s*(%s)\s*\)" % (SON, SON))
# Ikkinchi nuqta LOOKAHEAD ichida: `(0,0) -- (5,0) -- (5,4)` kabi
# zanjirli yo'lda ikkinchi kesma ham tutilsin. Nuqtani «yeb qo'ysak»,
# keyingi qidiruv undan KEYIN boshlanadi va o'rtadagi kesma tushib
# qoladi -- qiya tekislikning tik yuzasi aynan shunday yozilgan.
KESMA = re.compile(r"\(\s*(%s)\s*,\s*(%s)\s*\)\s*--\s*"
                   r"(?=\(\s*(%s)\s*,\s*(%s)\s*\))" % (SON, SON, SON, SON))
TORTBURCHAK = re.compile(
    r"\(\s*(%s)\s*,\s*(%s)\s*\)\s*rectangle\s*"
    r"\(\s*(%s)\s*,\s*(%s)\s*\)" % (SON, SON, SON, SON))
FZBLOK = re.compile(r"\\fzblok\{(%s)\}\{(%s)\}\{([\d.]+)\}" % (SON, SON))
# G'altak oddiy doira bilan ham chiziladi. Radiusi kichik doira --
# g'altak yoki sharcha; kattasi -- aylana traektoriya yoki disk.
DOIRA = re.compile(r"\(\s*(%s)\s*,\s*(%s)\s*\)\s*circle\s*"
                   r"\(\s*([\d.]+)\s*\)" % (SON, SON))
BUYRUQ = re.compile(r"\\(?:draw|fill|filldraw|path|node|shade)\b[^;]*;"
                    r"|\\fzblok\{[^{}]*\}\{[^{}]*\}\{[^{}]*\}")


def _almashtir(nuqtalar, siljish, burchak, miqyos):
    """Lokal koordinatani GLOBALGA o'tkazadi.

    Scope `shift`/`rotate` bilan berilgan bo'lsa, ichidagi shakllarning
    koordinatalari boshqa scope dagilar bilan solishtirib bo'lmaydi --
    avval bir tekislikka keltirish kerak. 96-savoldagi g'altak scope
    tashqarisida, ip esa `rotate=53` scope ichida edi: shu sababli
    ularning ulanmagani sezilmay qolgan.
    """
    dx, dy = siljish
    rad = math.radians(burchak)
    ko, si = math.cos(rad), math.sin(rad)
    chiq = []
    for x, y in nuqtalar:
        x, y = x * miqyos, y * miqyos
        chiq.append((dx + x * ko - y * si, dy + x * si + y * ko))
    return chiq


def _shakllar(matn: str):
    """Chizmadagi kesma, to'rtburchak va g'altaklarni GLOBAL o'qiydi."""
    kesmalar, tortburchaklar, galtaklar, iplar = [], [], [], []
    stek = [((0.0, 0.0), 0.0, 1.0)]
    joy = 0
    while joy < len(matn):
        b = SCOPE_BOSH.search(matn, joy)
        o = SCOPE_OXIR.search(matn, joy)
        keyingi = min([m.start() for m in (b, o) if m] or [len(matn)])
        _oqi(matn[joy:keyingi], stek[-1], kesmalar, tortburchaklar,
             galtaklar, iplar)
        if keyingi == len(matn):
            break
        if b and b.start() == keyingi:
            ota = stek[-1]
            xos = b.group(1) or ""
            s = SILJISH.search(xos)
            r = BURILISH.search(xos)
            m = MIQYOS.search(xos)
            yangi = (float(s.group(1)), float(s.group(2))) if s else (0.0, 0.0)
            # Ichma-ich scope: ota almashtirishi ham qo'llanadi.
            (ox, oy), ob, om = ota
            nuqta = _almashtir([yangi], (ox, oy), ob, om)[0]
            stek.append((nuqta,
                         ob + (float(r.group(1)) if r else 0.0),
                         om * (float(m.group(1)) if m else 1.0)))
            joy = b.end()
        else:
            if len(stek) > 1:
                stek.pop()
            joy = o.end()
    return kesmalar, tortburchaklar, galtaklar, iplar


def _qirrada(p, quti, tol=0.09) -> bool:
    """Nuqta to'rtburchakning QIRRASIDA turibdimi (lokal koordinatada)."""
    (ax, ay), (bx, by) = quti
    chap, ong = min(ax, bx), max(ax, bx)
    past, tep = min(ay, by), max(ay, by)
    x, y = p
    if not (chap - tol <= x <= ong + tol and past - tol <= y <= tep + tol):
        return False
    return (min(abs(x - chap), abs(x - ong)) <= tol
            or min(abs(y - past), abs(y - tep)) <= tol)


def _oqi(bolak, almash, kesmalar, tortburchaklar, galtaklar, iplar):
    """Bitta scope darajasidagi shakllarni o'qiydi.

    IP shu yerda aniqlanadi: bir uchi JISM qirrasida turgan kesma.
    Buni lokal koordinatada qilish shart -- jism va uning ipi har doim
    bitta scope ichida yoziladi, boshqa scope ga o'tkazilgach esa
    to'rtburchak burilib ketadi va «qirrada» sinovi murakkablashadi.
    """
    siljish, burchak, miqyos = almash
    lokal_quti, lokal_kesma = [], []
    for buyruq in BUYRUQ.finditer(bolak):
        matn = buyruq.group(0)
        fz = FZBLOK.search(matn)
        if fz:
            (gx, gy), = _almashtir([(float(fz.group(1)), float(fz.group(2)))],
                                   siljish, burchak, miqyos)
            galtaklar.append((gx, gy, float(fz.group(3)) * miqyos))
            continue
        # G'altak QIRRASI bilan chiziladi (`\draw`). Yolg'iz `\fill`
        # bilan chizilgan mayda doira -- markaz NUQTASI: 29014-savolda
        # sharning markazi shunday qo'yilgan va u g'altak deb
        # o'qilgandan keyin, sharga to'g'ri tegib turgan ip «yetib
        # bormagan» bo'lib chiqqan edi.
        chizilgan = matn.lstrip().startswith(("\\draw", "\\filldraw"))
        for d in (DOIRA.finditer(matn) if chizilgan else ()):
            r = float(d.group(3)) * miqyos
            if not 0.10 <= r <= 0.45:
                continue
            (gx, gy), = _almashtir([(float(d.group(1)), float(d.group(2)))],
                                   siljish, burchak, miqyos)
            galtaklar.append((gx, gy, r))
        for t in TORTBURCHAK.finditer(matn):
            quti = ((float(t.group(1)), float(t.group(2))),
                    (float(t.group(3)), float(t.group(4))))
            lokal_quti.append(quti)
            p = _almashtir(list(quti), siljish, burchak, miqyos)
            tortburchaklar.append((p[0], p[1], burchak))
        for k in KESMA.finditer(matn):
            juft = ((float(k.group(1)), float(k.group(2))),
                    (float(k.group(3)), float(k.group(4))))
            lokal_kesma.append(juft)
            p = _almashtir(list(juft), siljish, burchak, miqyos)
            kesmalar.append((p[0], p[1]))

    for n, e in lokal_kesma:
        for quti in lokal_quti:
            if _qirrada(n, quti) and not _qirrada(e, quti):
                yaqin, uzoq = n, e
            elif _qirrada(e, quti) and not _qirrada(n, quti):
                yaqin, uzoq = e, n
            else:
                continue
            p = _almashtir([yaqin, uzoq], siljish, burchak, miqyos)
            iplar.append((p[0], p[1]))
            break


def chizma_nuqsonlari(matn: str) -> list[str]:
    """TikZ chizmasidagi joylashuv nuqsonlari."""
    if "tikzpicture" not in matn:
        return []
    try:
        kesmalar, tortburchaklar, galtaklar, iplar = _shakllar(matn)
    except (ValueError, IndexError):
        return []
    top = _galtak_ipi(galtaklar, iplar)
    top.extend(_osilgan_yuk(kesmalar, tortburchaklar, galtaklar))
    return top[:2]


def _galtak_ipi(galtaklar, iplar) -> list[str]:
    """Jismdan chiqqan ip g'altakka YETIB BORISHI kerak.

    Ulanmagan ip kuch uzatmaydi: o'quvchi chizmaga qarab ikkita
    ALOHIDA jism ko'radi va sistemani bog'lamaydi.

    «Eng yaqin nuqta» bo'yicha tekshirib bo'lmaydi: 96-savolda qiya
    tekislikning CHO'QQISI g'altak markazidan atigi 0,18 uzoqlikda
    turadi va sinovni yolg'ondan qanoatlantirar edi. Shuning uchun
    aynan IP qaraladi -- bir uchi jismda turgan kesma.
    """
    top = []
    for (nx, ny), (ex, ey) in iplar:
        uz = math.hypot(ex - nx, ey - ny)
        if uz < 0.05:
            continue
        ux, uy = (ex - nx) / uz, (ey - ny) / uz
        for gx, gy, r in galtaklar:
            vx, vy = gx - nx, gy - ny
            t = vx * ux + vy * uy                 # ip bo'ylab proyeksiya
            tik = math.hypot(vx - t * ux, vy - t * uy)   # chiziqdan chetlanish
            # G'altak ipning DAVOMIDA va uning chizig'ida turibdimi
            if tik > r * 1.6 or t < uz * 0.5:
                continue
            oraliq = math.hypot(gx - ex, gy - ey)
            # Yetishmagan bo'lak ipning O'ZIDAN qisqa bo'lishi kerak.
            # 35535-savolda ip uzunligi 0,32, «g'altak» esa 0,92
            # naridagi OSILGAN YUK edi -- u boshqa jism, shu ipning
            # davomi emas.
            if oraliq > uz * 0.6:
                continue
            if oraliq > r * 1.4:
                top.append("ip g'altakka yetib bormagan (g'altak %.2f,%.2f "
                           "r=%.2f; ip uchi %.2f uzoqlikda)"
                           % (gx, gy, r, oraliq))
            break
    return top


def _osilgan_yuk(kesmalar, tortburchaklar, galtaklar) -> list[str]:
    """G'altakdan osilgan yuk boshqa yuzaga tegib turmasin.

    Tegib turgan jismga tayanch reaksiyasi qo'shiladi, masala esa uni
    erkin osilgan deb hisoblaydi -- javob chiqmaydi.
    """
    tiklar = []
    for (x1, y1), (x2, y2) in kesmalar:
        if abs(x1 - x2) < 0.02 and abs(y1 - y2) > 0.4:
            tiklar.append((x1, min(y1, y2), max(y1, y2)))

    top = []
    for (ax, ay), (bx, by), burchak in tortburchaklar:
        # Burilgan jism qiya tekislikda yotadi -- u osilgan yuk emas.
        if abs(burchak) > 1:
            continue
        chap, ong = min(ax, bx), max(ax, bx)
        past, tep = min(ay, by), max(ay, by)
        ip = None
        for x, y1, y2 in tiklar:
            if chap < x < ong and abs(y1 - tep) < 0.08:
                if any(abs(x - gx) < r * 1.6 and abs(y2 - gy) < r * 1.6
                       for gx, gy, r in galtaklar):
                    ip = x
                    break
        if ip is None:
            continue
        for x, y1, y2 in tiklar:
            # Uchi yukning qirrasida tugagan kesma -- bu ham ip, yuza emas.
            if (x == ip or abs(y1 - tep) < 0.08 or abs(y2 - past) < 0.08
                    or abs(y2 - tep) < 0.08 or abs(y1 - past) < 0.08):
                continue
            if y2 < past or y1 > tep:
                continue
            if chap - 0.05 < x < ong + 0.05:
                top.append("osilgan yuk vertikal yuzaga tegib turibdi "
                           "(yuza x=%g, yuk %g..%g)" % (x, chap, ong))
                break
    return top


CHIQARILGAN = "materials/qoshimcha/chiqarilgan.json"
_chiqarilgan_kesh = None


def _chiqarilgan(subtopic_id: int) -> dict:
    """Shu qism-mavzudan qo'llanmaga olinmaydigan savollar."""
    global _chiqarilgan_kesh
    if _chiqarilgan_kesh is None:
        try:
            with open(CHIQARILGAN, encoding="utf-8") as f:
                _chiqarilgan_kesh = json.load(f)
        except (OSError, ValueError):
            _chiqarilgan_kesh = {}
    d = _chiqarilgan_kesh.get(str(subtopic_id), {})
    return d if isinstance(d, dict) else {}


def qism_tekshir(db, subtopic_id: int) -> tuple[int, list[str]]:
    """Bir qism-mavzuning hujjatga tushgan savollarini tekshiradi."""
    rows = db.execute(
        "SELECT q.id, q.latex_body, q.options_json, q.answer_key, "
        "       q.figure_kind, q.source_book, q.source_pdf, t.subject_id "
        "FROM question_bank_v2 q JOIN method_types m "
        "  ON m.id = q.method_type_id JOIN topics t ON t.id = m.topic_id "
        "WHERE m.subtopic_id = ? AND q.status = 'qc_passed'",
        (subtopic_id,)).fetchall()
    chiqarilgan = _chiqarilgan(subtopic_id)
    xabar = []
    for r in rows:
        # Qo'llanmaga OLINMAYDIGAN savol qayta-qayta sanalmaydi: uning
        # nuqsoni ko'rilgan, sababi `chiqarilgan.json` da yozilgan.
        # Aks holda hal qilingan 15 ta buzuq ko'chirma har yugurishda
        # ro'yxatni to'ldirib, YANGI nuqsonni ko'rinmas qiladi.
        if str(r["id"]) in chiqarilgan:
            continue
        for n in nuqsonlar(r):
            xabar.append(f"      {r['id']}: {n}")
    return len(rows), xabar


def main() -> int:
    argv = [a for a in sys.argv[1:] if a.isdigit()]
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    if "--qism" in sys.argv:
        qismlar = [int(sys.argv[sys.argv.index("--qism") + 1])]
    elif argv:
        qismlar = [r["id"] for r in db.execute(
            "SELECT id FROM subtopics WHERE topic_id = ? ORDER BY \"order\"",
            (int(argv[0]),))]
    else:
        # Ustun nomi `subtopic_id` -- `id` emas. Argumentsiz rejim shu
        # sababli hech qachon ishlamagan (IndexError bilan tushgan).
        qismlar = [r["subtopic_id"] for r in db.execute(
            "SELECT DISTINCT subtopic_id FROM method_types "
            "WHERE subtopic_id IS NOT NULL ORDER BY 1")]

    jami_n = jami_s = 0
    print(f"{'QISM':<8}{'SAVOL':>7}{'NUQSON':>8}  NOM")
    print("-" * 74)
    for sid in qismlar:
        nom = db.execute("SELECT name FROM subtopics WHERE id = ?",
                         (sid,)).fetchone()
        n, xabar = qism_tekshir(db, sid)
        jami_s += n
        jami_n += len(xabar)
        if n == 0 and not xabar:
            continue
        belgi = " " if not xabar else "!"
        print(f"{belgi}{sid:<7}{n:>7}{len(xabar):>8}  "
              f"{(nom['name'] if nom else '')[:44]}")
        for x in xabar[:6]:
            print(x)
        if len(xabar) > 6:
            print(f"      ... yana {len(xabar) - 6} ta")
    print("-" * 74)
    print(f"{'JAMI':<8}{jami_s:>7}{jami_n:>8}")
    return 1 if jami_n else 0


if __name__ == "__main__":
    raise SystemExit(main())
