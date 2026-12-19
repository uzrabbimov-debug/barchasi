# -*- coding: utf-8 -*-
"""Strukturaviy MATH QA — PDF matnini emas, HUJJAT TUZILMASINI tekshiradi.

Nega matn qidiruvi darvoza emas: `pdftotext` guruh sarlavhasi bilan
masala raqamini bir-biriga qo'shib yuboradi ("11--20." + "66." ->
"6668-.-71-B.-C..."), natijada PDFda bor masala topilmay yolg'on FAIL
chiqadi. Shuning uchun tekshiruv `.tex` tanasi va generator bergan
qatorlar ustida bajariladi.

Oltita tekshiruv (hammasi PASS bo'lsa MATH QA PASS):

  soni          -- chiqarilgan masalalar soni reyestrda kutilganiga teng
  blok_yopiq    -- har `\\begin{misolblok}` yopilgan, `\\misolQator`
                   argumentlari muvozanatli
  tartib        -- N lar 1..k uzluksiz; manba raqamlari takrorlanmagan
                   va reyestr to'plamiga mos
  formula       -- har masalada `$` juft, `\\begin/\\end` muvozanatli
  chizma        -- manbada chizma bo'lgan masalada chizma hujjatda ham
                   bor (`tikzpicture`, `\chizma{}` yoki `\shakl{}`)
  variant       -- manba formati saqlangan: manbada A/B/C/D bo'lmasa,
                   hujjatda ham to'qib qo'shilmagan
  maydon        -- har masalaga ish maydoni biriktirilgan (A..E)
"""
from __future__ import annotations

import re

MAYDON_QIYMAT = {"32mm", "46mm", "62mm", "76mm", "96mm"}
CHIZMA = ("\\begin{tikzpicture}", "\\chizma{", "\\shakl{")


def _chizmali(matn: str) -> bool:
    return any(x in matn for x in CHIZMA)
# Test varianti: `A) ... B) ... C)` yonma-yon. Harf oldidan `(`
# kelsa bu TikZ koordinatasi (`\coordinate (A) at ...`) -- variant
# emas; oraliq ham qisqa bo'lishi shart.
HARF = r"(?<![(\w])%s\)"
VARIANT = re.compile(
    (HARF % "A") + r"\s.{0,200}?" + (HARF % "B")
    + r"\s.{0,200}?" + (HARF % "C") + r"|\\variantlar\b", re.S)


def _argumentlar(tana: str, buyruq: str) -> list[list[str]]:
    """`\\buyruq{...}{...}` argumentlarini qavs muvozanati bilan ajratadi."""
    natija = []
    for m in re.finditer(re.escape("\\" + buyruq) + r"\{", tana):
        i = m.end() - 1
        arglar = []
        while i < len(tana) and tana[i] == "{":
            chuqur, j = 0, i
            while j < len(tana):
                if tana[j] == "\\":
                    j += 2
                    continue
                if tana[j] == "{":
                    chuqur += 1
                elif tana[j] == "}":
                    chuqur -= 1
                    if chuqur == 0:
                        break
                j += 1
            if chuqur != 0:
                arglar.append(None)          # yopilmagan qavs
                break
            arglar.append(tana[i + 1:j])
            i = j + 1
        natija.append(arglar)
    return natija


def _guruhsiz(matn: str) -> tuple[str, str]:
    """Blok matnini (guruh sarlavhasi, masalaning o'z matni) ga ajratadi.

    Kitob bir chizmani bir guruh masalaga berishi mumkin; u holda
    chizma `\\guruh{...}{...}` ichida turadi va masalaning o'ziga
    tegishli emas.
    """
    if not matn.startswith("\\guruh"):
        return "", matn
    i = len("\\guruh")
    while i < len(matn) and matn[i] == "{":
        chuqur, j = 0, i
        while j < len(matn):
            if matn[j] == "\\":
                j += 2
                continue
            if matn[j] == "{":
                chuqur += 1
            elif matn[j] == "}":
                chuqur -= 1
                if chuqur == 0:
                    break
            j += 1
        if chuqur != 0:
            return "", matn
        i = j + 1
    return matn[:i], matn[i:]


def tekshir(tana: str, qatorlar: list[dict], kutilgan: int,
            manba_raqamlari: set[int] | None = None,
            manbada_variant: bool = False,
            manba_tanasi: str | None = None) -> dict:
    """Hujjat tuzilmasini tekshiradi; `{tekshiruv: bool}` qaytaradi."""
    n = len(qatorlar)
    bloklar = _argumentlar(tana, "misolQator")

    # ── blok yopiqligi ────────────────────────────────────────
    ochiq = tana.count("\\begin{misolblok}")
    yopiq = tana.count("\\end{misolblok}")
    blok_yopiq = (ochiq == yopiq == n == len(bloklar)
                  and all(a is not None and len(a) >= 2 for a in bloklar))

    # ── tartib ────────────────────────────────────────────────
    nlar = [q["N"] for q in qatorlar]
    manbalar = [q["Savol raqami"] for q in qatorlar]
    tartib = (nlar == list(range(1, n + 1))
              and len(set(manbalar)) == len(manbalar))
    if manba_raqamlari is not None:
        tartib = tartib and set(manbalar) <= manba_raqamlari

    # ── formula butunligi ─────────────────────────────────────
    formula = True
    for a in bloklar:
        if not a or a[0] is None:
            formula = False
            break
        # `\$` -- valyuta belgisi (matn), matematik rejim emas.
        matn = re.sub(r"\\\\|\\[$%&#_{}]", "", a[0])
        if matn.count("$") % 2:
            formula = False
            break
        for muhit in set(re.findall(r"\\begin\{(\w+\*?)\}", matn)):
            if matn.count("\\begin{%s}" % muhit) != matn.count("\\end{%s}" % muhit):
                formula = False
                break

    # ── chizma yo'qolmagan ────────────────────────────────────
    chizmali_qator = {q["N"] for q in qatorlar if q.get("Chizma bor") == "ha"}
    chizma = True
    for a, q in zip(bloklar, qatorlar):
        if not (a and a[0]):
            chizma = False
            break
        # Guruh sarlavhasi ajratiladi: kitob bir chizmani bir guruh
        # masalaga berishi mumkin, u masalaning O'Z chizmasi emas.
        _guruh, ozi = _guruhsiz(a[0])
        if _chizmali(ozi) != (q["N"] in chizmali_qator):
            chizma = False
            break

    # ── variant formati: manbada yo'q bo'lsa, to'qilmagan ─────
    hujjatda = len(VARIANT.findall(tana))
    if manba_tanasi is not None:
        # Kitobda nechta variant guruhi bo'lsa, hujjatda ham shuncha
        # bo'lishi shart: kam bo'lsa yo'qolgan, ko'p bo'lsa to'qilgan.
        variant = hujjatda == len(VARIANT.findall(manba_tanasi))
    else:
        variant = bool(hujjatda) == manbada_variant

    # ── ish maydoni har masalaga biriktirilgan ────────────────
    maydon = all(a and len(a) >= 2 and a[1] in MAYDON_QIYMAT for a in bloklar)

    return {
        "soni": n == kutilgan,
        "blok_yopiq": blok_yopiq,
        "tartib": tartib,
        "formula": formula,
        "chizma": chizma,
        "variant": variant,
        "maydon": maydon,
    }

def kontekst(tana: str) -> tuple[str, str]:
    """Hujjat tanasini (nazariya, amaliyot) ga ajratadi.

    Amaliyot -- `\\misolQator` ning birinchi argumenti, ya'ni
    o'quvchi mustaqil ishlaydigan mashq matni. Qolgani nazariya:
    qoida bloklari, namuna misollar, sarlavhalar.
    """
    amaliyot = []
    for arglar in _argumentlar(tana, "misolQator"):
        if arglar and arglar[0]:
            amaliyot.append(arglar[0])
    qolgan = tana
    for x in amaliyot:
        qolgan = qolgan.replace(x, "", 1)
    return qolgan, "\n".join(amaliyot)


_BOSHLIQ = re.compile(r"\\[a-zA-Z]+\*?|[^0-9A-Za-z]+")


def _tugun(matn: str) -> str:
    """Solishtirish uchun matnni normallashtiradi (buyruq, bo'sh joy)."""
    return _BOSHLIQ.sub("", matn).lower()


def nusxa(nazariya: str, amaliyot_bloklari: list[str],
          eng_kam: int = 24) -> list[str]:
    """Nazariya namunasida AYNAN takrorlangan mashq shartlari.

    Bo'sh ro'yxat -- LEAKAGE QA PASS. `eng_kam` dan qisqa shartlar
    tekshirilmaydi: "$x+1=0$" kabi qisqa ifoda tasodifan ham
    uchrashi mumkin va u javobni ochmaydi.
    """
    naz = _tugun(nazariya)
    topilgan = []
    for blok in amaliyot_bloklari:
        t = _tugun(re.sub(r"\\masala\{\d+\}", "", blok))
        if len(t) >= eng_kam and t in naz:
            topilgan.append(blok.strip()[:120])
    return topilgan
