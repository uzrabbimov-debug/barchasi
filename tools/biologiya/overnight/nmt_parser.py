# -*- coding: utf-8 -*-
"""UzBMB namunaviy test PDF'larini (nmt01/02/04) savol atomlariga ajratadi.

Matn PDF'dan so'zma-so'z olinadi. Hech bir so'z, variant yoki javob
qo'shilmaydi: variant topilmasa bo'sh qoladi, kalit PDF'da bo'lmasa
`correct_key` bo'sh qoladi.

Ikki ustunli sahifa: bloklar (ustun, y) tartibida o'qiladi. Bloklar
orasiga `BLOK` belgisi qo'yiladi — nmt02 da izoh variantlardan alohida
blokda turadi, D variantining oxiri shu belgidan aniqlanadi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

BLOK = "\n␞\n"            # ␞ — blok chegarasi
SARLAVHA = re.compile(r"^\s*(Biologiya fanidan namunaviy test topshiriqlari|BIOLOGIYA)\s*$")
BALL = re.compile(r"\[(\d+,\d+)\s*ball\]")
KALIT = re.compile(r"To\S{0,2}g\S{0,2}ri javob:\s*([A-D])")
MANBA = re.compile(r"Manba:\s*(.+)", re.S)
VARIANT = re.compile(r"(?:(?<=\n)|(?<=^)|(?<=␞\n))\s*([A-D])\s?\)")


@dataclass
class Savol:
    fayl: str
    raqam: int
    betlar: list[int] = field(default_factory=list)
    xom: str = ""
    stem: str = ""
    variantlar: dict[str, str] = field(default_factory=dict)
    kalit: str | None = None
    izoh: str = ""
    manba_matn: str = ""
    ball: str | None = None
    ochiq: bool = False
    ochiq_qismlar: list[str] = field(default_factory=list)


def _bloklar(yol: Path) -> list[tuple[int, str]]:
    """(pdf_bet, blok_matn) — o'qish tartibida."""
    import fitz
    d = fitz.open(str(yol))
    natija: list[tuple[int, str]] = []
    try:
        for i, bet in enumerate(d):
            w, h = bet.rect.width, bet.rect.height
            bl = []
            for b in bet.get_text("blocks"):
                x0, y0, x1, y1, matn = b[0], b[1], b[2], b[3], b[4]
                t = matn.strip()
                if not t:
                    continue
                if y0 < 0.05 * h and SARLAVHA.match(t.split("\n")[0]):
                    continue
                if y0 > 0.94 * h and re.fullmatch(r"\d{1,3}", t):
                    continue            # sahifa raqami
                if SARLAVHA.match(t):
                    continue
                ustun = 0 if x0 < w / 2 - 15 else 1
                if x1 - x0 > 0.7 * w:   # butun kenglikdagi blok
                    ustun = -1
                bl.append((ustun, y0, x0, t))
            # butun kenglikdagi bloklar o'z y o'rnida: oddiylik uchun
            # bet bir ustunli bo'lsa tartib y bo'yicha
            if all(u == -1 for u, *_ in bl) or not any(u == 1 for u, *_ in bl):
                bl.sort(key=lambda z: (z[1], z[2]))
            else:
                bl.sort(key=lambda z: (0 if z[0] in (-1, 0) else 1, z[1], z[2]))
            natija.extend((i + 1, t) for *_, t in bl)
    finally:
        d.close()
    return natija


def ajrat(yol: Path, kutilgan: int | None = None) -> list[Savol]:
    """PDF → savollar. Raqamlar ketma-ket bo'lishi shart (1, 2, 3 …)."""
    bloklar = _bloklar(yol)
    # matn oqimi va har belgi qaysi betdan kelgani
    oqim = ""
    bet_xarita: list[tuple[int, int]] = []     # (boshlanish_indeks, bet)
    for bet, t in bloklar:
        bet_xarita.append((len(oqim), bet))
        oqim += t + BLOK

    def bet_of(idx: int) -> int:
        b = bet_xarita[0][1]
        for s, p in bet_xarita:
            if s <= idx:
                b = p
            else:
                break
        return b

    # Nomzodlar: satr boshidagi «N.». Jadval qatorlari ham «1.», «2.»
    # bilan boshlanadi, shuning uchun N-savol boshi deb avvalgi savol
    # to'liq tugagan (D) varianti yoki «Javob:» bor) birinchi nomzod
    # olinadi; bunday nomzod bo'lmasa — birinchisi.
    nomzodlar: dict[int, list[int]] = {}
    for m in re.finditer(r"(?:^|\n)(\d{1,2})\.(?=\s)", oqim):
        nomzodlar.setdefault(int(m.group(1)), []).append(m.start(1))
    boshlar: list[tuple[int, int]] = []
    n, oldingi = 1, -1
    while n in nomzodlar:
        keyin = [s for s in nomzodlar[n] if s > oldingi]
        if not keyin:
            break
        tanlov = keyin[0]
        if boshlar:
            for s in keyin:
                oraliq = oqim[oldingi:s]
                if re.search(r"(?:^|\n|␞)\s*D\s?\)", oraliq) or "Javob:" in oraliq:
                    tanlov = s
                    break
        boshlar.append((n, tanlov))
        oldingi, n = tanlov, n + 1
    savollar: list[Savol] = []
    for k, (n, s) in enumerate(boshlar):
        e = boshlar[k + 1][1] if k + 1 < len(boshlar) else len(oqim)
        xom = oqim[s:e]
        q = Savol(fayl=yol.name, raqam=n, xom=xom.replace(BLOK, "\n").strip())
        q.betlar = sorted({bet_of(s), bet_of(max(s, e - 2))})
        _toldir(q, xom)
        savollar.append(q)
    if kutilgan is not None and len(savollar) != kutilgan:
        raise ValueError(f"{yol.name}: {len(savollar)} savol, kutilgan {kutilgan}")
    return savollar


def _toldir(q: Savol, xom: str) -> None:
    body = re.sub(r"^\d{1,2}\.\s*", "", xom, count=1)
    m = BALL.search(body)
    if m:
        q.ball = m.group(1)
    k = KALIT.search(body)
    if k:
        q.kalit = k.group(1)
    man = MANBA.search(body)
    if man:
        q.manba_matn = _toza(man.group(1))
        body_k = body[: man.start()]
    else:
        body_k = body
    if k:
        body_k = body_k[: k.start()] if k.start() < len(body_k) else body_k

    # variantlar: A) … D) ketma-ket, har biri bir marta
    pozitsiya: dict[str, re.Match] = {}
    for vm in VARIANT.finditer(body_k):
        h = vm.group(1)
        kerak = "ABCD"[len(pozitsiya)] if len(pozitsiya) < 4 else None
        if h == kerak:
            pozitsiya[h] = vm
    if len(pozitsiya) == 4:
        harflar = list(pozitsiya)
        q.stem = _toza(body_k[: pozitsiya["A"].start()])
        for i, h in enumerate(harflar):
            s = pozitsiya[h].end()
            e = pozitsiya[harflar[i + 1]].start() if i + 1 < 4 else len(body_k)
            matn = body_k[s:e]
            if h == "D":
                # D varianti birinchi blok chegarasida tugaydi (nmt02 izohi alohida blok)
                cut = matn.find(BLOK.strip("\n"))
                if q.kalit:
                    # kalitli to'plamda (nmt02) izoh bosh harfli yangi satrdan
                    # boshlanadi; variant davomi esa kichik harf bilan
                    m2 = re.search(r"\n(?=[A-ZА-ЯЎҚҒҲ]|\d+\)|[a-z]\)\s)", matn.lstrip())
                    if m2:
                        c2 = m2.start() + (len(matn) - len(matn.lstrip()))
                        cut = c2 if cut < 0 else min(cut, c2)
                if cut >= 0:
                    q.izoh = _toza(matn[cut:])
                    matn = matn[:cut]
            q.variantlar[h] = _toza(matn)
    else:
        q.stem = _toza(body_k)
    if "Javob:" in body and len(pozitsiya) < 4:
        q.ochiq = True
        q.ochiq_qismlar = re.findall(r"Javob:\s*([a-z])\)", body)
        q.stem = _toza(body_k.split("Javob:")[0])
    q.stem = BALL.sub("", q.stem).strip()


def _toza(s: str) -> str:
    s = s.replace("␞", "\n")
    s = re.sub(r"Diqqat! Javoblaringizni.*?yozing\.", "", s, flags=re.S)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\s*\n\s*", " ", s)
    return s.strip()
