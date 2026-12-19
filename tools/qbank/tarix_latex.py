# -*- coding: utf-8 -*-
"""Tarix manba matnini render qilinadigan LaTeX ga aylantiradi.

`fizika_latex.py` ning tarix ekvivalenti. Chiqish shakli mavjud korpus
bilan AYNAN bir xil, shuning uchun `bank_to_bot.variantlar_jadvaldan()`
uni o'zgarishsiz o'qiy oladi:

    <savol matni>
    \\par\\medskip
    \\noindent\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}
    A) ... & B) ... \\\\[1.6ex]
    C) ... & D) ...
    \\end{tabular}

FARQI — ustunlar soni. Tarix variantlari ko'pincha to'liq gap
("Mahalliy zodagonlarning qo'llab-quvvatlashi natijasida"). Ularni 45 mm
li ikki ustunga tiqishtirish matnni o'qib bo'lmas holga keltiradi va
90 mm li qog'ozdan chiqib ketadi. Shuning uchun variant uzun bo'lsa
BITTA ustunga o'tiladi — jadval shakli o'zgarmaydi, faqat kengligi.

MANBA MATNI BUZUQ KELADI. 48 ta tarix PDF sida shrift xaritasi buzilgan:

    ‗ (U+2017)  12 534 marta   — `o‗z` aslida `o'z`
    ‘ (U+2018)   9 893 marta   — `ta‘sir` aslida `ta'sir`
    ’ (U+2019)   1 829 marta

Bu belgilar Latin Modern shriftida YO'Q. xelatex ularni JIMGINA tashlab
ketadi (xato bermaydi) — natijada rasmda `oz`, `tasir` bo'lib chiqadi va
buni faqat odam ko'zi payqaydi. Shuning uchun normallashtirish MAJBURIY
va `tekshir()` bilan darvozaga ulanadi.
"""
from __future__ import annotations

import re

# ── apostrof va qo'shtirnoq ──────────────────────────────────────
# O'zbek lotin yozuvida `o'` va `g'` — HARFNING bir qismi. Manbada ular
# uch xil belgi bilan yozilgan; hammasi bitta to'g'ri belgiga keltiriladi.
APOSTROF = "'"

# `‘` va `’` ikki vazifada keladi: (1) harf ichidagi apostrof (`ta‘sir`),
# (2) qo'shtirnoq (`‘Avesto’`). Farqi joylashuvida: harf ichidagisining
# ikki yonida ham HARF turadi. Shu qoida bilan ajratiladi — aks holda
# qo'shtirnoqlar apostrofga aylanib matn ma'nosi buziladi.
# U+02BB (ʻ) va U+02BC (ʼ) — o'zbek lotin yozuvining RASMIY belgilari
# (`oʻzbek`, `maʼno`). 2022–2024 yilgi YANGI darsliklarda aynan shular
# ishlatilgan: `yangikitob/` papkasida ʻ 3668, ʼ 526 marta uchraydi.
# Latin Modern shriftida ular YO'Q — xelatex jimgina tashlab ketadi va
# rasmda `ozbek`, `mano` bo'lib chiqadi. Ro'yxatda yo'q edi (2026-08-26).
# U+201E („) va U+201F (‟) — «Milliy sertifikat testlari» to'plamida
# apostrof vazifasida keladi: `Po„lat qiroli`, `ta‟minlab`. O'lchandi
# (2026-09-05, tarix PDF korpusi): „ 1366 marta, shundan 1130 tasi ikki
# harf orasida; ‟ 419 marta, 414 tasi harf orasida. Ro'yxatda yo'q edi
# va savol matniga `Po„lat` bo'lib tushardi.
HARF_ICHIDA = re.compile(
    r"(?<=[\w])[\u2018\u2019\u2017\u02bb\u02bc\u201e\u201f](?=[\w])",
    re.UNICODE)

QOSHTIRNOQ = [
    ("\u201c", "<<"), ("\u201d", ">>"),      # “ ”
    ("\u00ab", "<<"), ("\u00bb", ">>"),      # « »
    ("\u201e", "<<"),                         # „ — ochuvchi qo'shtirnoq
    ("\u2018", "<<"), ("\u2019", ">>"),      # qolgan ‘ ’ — qo'shtirnoq
]

# LaTeX da maxsus ma'noli belgilar. `\` va `$` ATAYLAB yo'q: tarix
# matnida ular uchramaydi, uchrasa esa bu manba buzuqligining belgisi va
# `tekshir()` uni ushlaydi (jimgina qochirib yuborish xatoni yashirardi).
QOCHISH = {
    "%": r"\%", "&": r"\&", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}

# Yillar oralig'i: `1917-1921` -> `1917--1921` (LaTeX en-dash).
# Faqat TO'RT xonali sonlar orasida — `10-15 ta` kabi iboralarga tegmaydi.
YILLAR_ORALIGI = re.compile(r"(?<!\d)(\d{4})\s*[-\u2013\u2014]\s*(\d{4})(?!\d)")

# Matnda qolib ketgan, savolga aloqasi yo'q kanal reklamasi.
REKLAMA = re.compile(r"@[A-Za-z_][A-Za-z0-9_]{2,}")

# Manba muallifining telefon raqami. `Milliy Sertifikat namunasidagi
# testlar (kitob).pdf` ning HAR betida kolontitul bor:
#     Mardon Halimov   Tarix sertifikat   +998997421608
# Bu raqam savol matniga tushsa ikki muammo: savol axlat bilan chiqadi
# va begona odamning telefon raqami mahsulot ichida tarqaladi.
TELEFON = re.compile(r"\+?998\s*\d{2}\s*\d{3}\s*\d{2}\s*\d{2}"
                     r"|\+?\d{2,3}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b")


def _apostroflar(s: str) -> str:
    # Yumshoq defis (U+00AD) — darslik sahifalovchisining bo'g'in
    # ko'chirish belgisi. Ko'rinmaydi, lekin matnga tushsa so'z
    # `mustahkam-lash` bo'lib qoladi. Yangi darsliklarda 8959 ta.
    # BUTUNLAY olib tashlanadi: qatorni xelatex o'zi bo'ladi.
    s = s.replace("\u00ad", "")
    s = HARF_ICHIDA.sub(APOSTROF, s)
    s = s.replace("\u2017", APOSTROF)      # qolgan ‗ — baribir apostrof
    # ʻ/ʼ so'z chetida ham keladi (`mustaqilligiʼ`, `ʻAvesto`).
    # Qo'shtirnoq vazifasida ishlatilmaydi, shuning uchun apostrof.
    s = s.replace("\u02bb", APOSTROF).replace("\u02bc", APOSTROF)
    # Harf orasida bo'lmagan ‟ ham apostrof; „ esa haqiqiy ochuvchi
    # qo'shtirnoq (`„Po`) — u pastdagi QOSHTIRNOQ ro'yxatida.
    s = s.replace("\u201f", APOSTROF)
    for xom, toza in QOSHTIRNOQ:
        s = s.replace(xom, toza)
    return s


def matn(s: str) -> str:
    """Manba matni -> LaTeX matni (matematik rejimsiz).

    Tartib muhim: avval apostrof (u `\\w` ga tayanadi va qochirish
    belgilarini ko'rmasligi kerak), keyin qochirish, oxirida tire.
    """
    if not s:
        return ""
    s = s.replace("\u00a0", " ")
    s = _apostroflar(s)
    s = "".join(QOCHISH.get(ch, ch) for ch in s)
    s = YILLAR_ORALIGI.sub(r"\1--\2", s)
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def stem_text(s: str) -> str:
    """Qidiruv uchun oddiy matn — LaTeX buyruqlarisiz, qochirishsiz."""
    if not s:
        return ""
    s = s.replace("\u00a0", " ")
    s = _apostroflar(s)
    s = s.replace("<<", "\u00ab").replace(">>", "\u00bb")
    return re.sub(r"\s+", " ", s).strip()


# Variant shu uzunlikdan oshsa jadval bir ustunga o'tadi. 45 mm ustunda
# 11pt shriftda bir qator ~28 belgi; 40 dan uzun variant ikki ustunda
# uch-to'rt qatorga yoyilib jadvalni o'qib bo'lmas qiladi.
BIR_USTUN_CHEGARA = 40


def variantlar_jadvali(variantlar: dict[str, str]) -> str:
    """{'A': '...', ...} -> `tabular`. Bo'sh bo'lsa bo'sh satr."""
    if not variantlar:
        return ""
    harflar = [h for h in ("A", "B", "C", "D", "E", "F") if variantlar.get(h)]
    if not harflar:
        return ""

    kataklar = {h: matn(variantlar[h]) for h in harflar}
    uzun = max(len(v) for v in kataklar.values()) > BIR_USTUN_CHEGARA

    if uzun:
        tavsif = r"@{}p{0.96\linewidth}@{}"
        qatorlar = ["%s) %s" % (h, kataklar[h]) for h in harflar]
    else:
        tavsif = r"@{}p{0.45\linewidth}p{0.45\linewidth}@{}"
        qatorlar = []
        for i in range(0, len(harflar), 2):
            juft = harflar[i:i + 2]
            qatorlar.append(" & ".join("%s) %s" % (h, kataklar[h]) for h in juft))

    ich = " \\\\[1.6ex]\n".join(qatorlar)
    return ("\\noindent\\begin{tabular}{%s}\n%s\n\\end{tabular}" % (tavsif, ich))


def savol_latex(savol_matni: str, variantlar: dict[str, str] | None) -> str:
    """To'liq `latex_body`: savol + variantlar jadvali."""
    bosh = matn(savol_matni)
    jadval = variantlar_jadvali(variantlar or {})
    if not jadval:
        return bosh
    return bosh + "\n\\par\\medskip\n" + jadval


# ── darvoza uchun tekshiruv ──────────────────────────────────────
# Render YIQILMAYDIGAN, lekin rasmda jimgina noto'g'ri chiqadigan
# nuqsonlar. Aynan shular odam ko'zisiz o'tib ketadi.
SHUBHALI = [
    ("xom_apostrof", re.compile(r"[\u2017\u2018\u2019\u02bb\u02bc\u201e\u201f]"),
     "normallashtirilmagan apostrof — shriftda yo'q, rasmda YO'QOLADI"),
    ("yumshoq_defis", re.compile(r"\u00ad"),
     "yumshoq defis — so'zni bo'ladi (`mustahkam-lash`)"),
    ("qochirilmagan", re.compile(r"(?<!\\)[%&#_]"),
     "LaTeX da maxsus ma'noli belgi qochirilmagan"),
    ("teskari_chiziq", re.compile(r"\\(?!\\|par|medskip|noindent|begin|end|%|&|#|_|"
                                  r"textasciitilde|textasciicircum|\[|\])"),
     "kutilmagan LaTeX buyrug'i — manbadan kelgan buzuq belgi bo'lishi mumkin"),
    ("reklama", REKLAMA,
     "kanal reklamasi savol matnida qolgan"),
    ("telefon", TELEFON,
     "telefon raqami savol matnida qolgan (manba kolontituli)"),
    ("kirill", re.compile(r"[\u0400-\u04FF]"),
     "kirill harfi — Latin Modern da yo'q, rasmda yo'qoladi"),
]


def _matn_qismlari(latex_body: str) -> list[str]:
    """`latex_body` dan FAQAT matn bo'laklarini ajratadi.

    Nega kerak. Tekshiruvni butun satrga qo'llash yolg'on signal beradi:
    jadvaldagi `&` ustun ajratuvchisi, `\\\\[1.6ex]` qator oxiri,
    `p{0.45\\linewidth}` esa ustun tavsifi — uchalasi ham qonuniy, lekin
    "qochirilmagan belgi" va "kutilmagan buyruq" naqshlariga tushadi.
    Yolg'on signal beradigan darvozaga hech kim ishonmaydi, shuning uchun
    tekshiruv faqat ODAM yozgan matnga qo'llanadi.
    """
    tana = latex_body or ""
    jadval = re.search(r"\\noindent\\begin\{tabular\}\{[^\n]*\}\n(.*?)\n\\end\{tabular\}",
                       tana, re.DOTALL)
    qismlar = []
    if jadval:
        bosh = tana[:jadval.start()]
        for qator in re.split(r"\\\\(?:\[[^\]]*\])?", jadval.group(1)):
            qismlar.extend(katak.strip() for katak in qator.split("&"))
    else:
        bosh = tana
    qismlar.append(re.sub(r"\\par\\medskip", "", bosh))
    return [q for q in qismlar if q]


# ── OCR buzilishini o'lchash ─────────────────────────────────────
# «Majburiy Fanlar 600 ta TEST.pdf» skanerdan OCR qilingan va matn
# qatlami buzuq: `Fossiya imperiyasining Buxoro amiriigidagi birin.hi`,
# variant harfi `B)` o'rniga `ts)`. Ajratuvchi bunday savolni «to'liq»
# deb qaytaradi (variantlar bor, matn bor) — 524 ta shunday savol.
#
# Ular bazaga tushsa, foydalanuvchi o'qib bo'lmaydigan savol ko'radi va
# buni HECH BIR mavjud darvoza ushlamaydi: LaTeX to'g'ri, render toza,
# variantlar joyida. Shuning uchun matn sifatini alohida o'lchash kerak.
# O'lchov TANLOVI o'lchash bilan hal qilindi. Sinalgan nomzodlar (1000
# so'zga uchrash, toza fayllar / buzuq fayl):
#
#     so'z ichida nuqta      0.0 - 6.8  /  16.4   -> 2.4x, zaif
#     bir harfli bo'lak      5.4 - 31.7 /  18.4   -> ajratmaydi
#     apostrof + bo'shliq    0.0 - 0.68 /   4.18  -> 6x, ANIQ
#
# G'olib: `qo' shimcha`, `ro' yxat` — apostrofdan keyin BO'SHLIQ.
# Toza o'zbek lotin yozuvida `o'` va `g'` harfning bir qismi va har doim
# harf bilan davom etadi; bo'shliq faqat OCR so'zni bo'lganda paydo
# bo'ladi.
APOSTROF_BOSHLIQ = re.compile(r"[oOgG]['‘’ʻ‗]\s")


def apostrof_buzuqligi(matn: str) -> float:
    """1000 so'zga nisbatan `o' ` uchrash soni. Toza matnda 1 dan kam."""
    sozlar = len((matn or "").split())
    if sozlar < 30:
        return 0.0
    return 1000.0 * len(APOSTROF_BOSHLIQ.findall(matn)) / sozlar


# Fayl darajasidagi chegara: eng yomon toza fayl 0.68, buzuq fayl 4.18.
# 1.5 ikkalasidan ham uzoq — chetdagi toza fayl ham, buzuqning
# yaxshiroq beti ham noto'g'ri tomonga o'tmaydi.
MANBA_CHEGARA = 1.5

# Bitta savol ichida ikki marta uchrashi — savol darajasidagi belgi.
# Bir marta uchrashi toza fayllarda ham bo'ladi (qator uzilishi), shuning
# uchun bittasi nuqson deb hisoblanmaydi: yolg'on signal darvozani
# ishonchsiz qiladi.
SAVOL_CHEGARA = 2


def tekshir(latex_body: str) -> list[tuple[str, str]]:
    """Render qilishdan OLDIN chaqiriladi. [(kalit, izoh), ...]"""
    qismlar = _matn_qismlari(latex_body)
    topilgan = []
    for kalit, naqsh, izoh in SHUBHALI:
        if any(naqsh.search(q) for q in qismlar):
            topilgan.append((kalit, izoh))

    butun = " ".join(qismlar)
    if len(APOSTROF_BOSHLIQ.findall(butun)) >= SAVOL_CHEGARA:
        topilgan.append(
            ("ocr_buzuq",
             "matn OCR dan buzuq: apostrofdan keyin bo'shliq "
             "(`qo' shimcha`) %d marta"
             % len(APOSTROF_BOSHLIQ.findall(butun))))
    return topilgan
