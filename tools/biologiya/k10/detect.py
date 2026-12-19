# -*- coding: utf-8 -*-
"""Darslik betlaridan savol / topshiriq atomlarini ajratish.

Faqat MANBADA BOR matn olinadi. Ochiq savolga variant qo'shilmaydi,
kalit faqat manbadagi «… javoblar: 1b, 2a» satridan olinadi.

Aniqlanadigan tuzilmalar:
  * raqamli savol: «N. …?» yoki buyruq fe'li / so'roq so'zi bilan tugagan
    (paragraf oxiridagi «Savol va topshiriqlar»);
  * raqamsiz savol zonasi: «1.», «2.» alohida satrda, matn boshqa satrda
    (drs09a tartibi) — raqam UNKNOWN deb yoziladi;
  * test: «N. …:» yoki «N. …?» dan keyin a) b) d) [e)] variantlar;
  * moslashtirish: «… juftlab yozing» / «muvofiqlikni aniqlang» + a)… va 1)…;
  * topshiriq: «N-topshiriq. …», «Jumboqni yeching. …», «Javob bering. …»;
  * kalit satri: «Tasdiqlovchi javoblar: 1b, 2d.», «Juftlab yozish javoblari: a-2, …»,
    «Tartibni aniqlovchi javoblar: 1e, 2g, …».
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

BUYRUQ = re.compile(
    r"(ayting|aytib bering|tushuntiring|tushuntirib bering|izohlang|ta.riflang|keltiring|aniqlang|yozing|"
    r"ko.rsating|tavsiflang|tavsif bering|gapirib bering|so.zlab bering|taqqoslang|solishtiring|sanab o.ting|"
    r"toping|isbotlang|asoslang|chizing|to.ldiring|belgilang|tuzing|hisoblang|yeching|nomlang|farqlang|"
    r"bering|tushuntiring|qiling|o.rganing|kuzating|tahlil qiling|xulosa chiqaring|misol keltiring|"
    r"объясните|назовите|опишите|сравните|укажите|докажите|приведите)\s*[.!]?\s*$", re.I)
SOROQ = re.compile(r"\b(qanday|nima|nimaga|nimalar|qaysi|nechta|necha|nega|qanaqa|qachon|qayerda|kim|"
                   r"nimadan|nimalardan|mumkinmi|bormi|farqi|farqlari)\b", re.I)
RAQAMLI = re.compile(r"^\s*(\d{1,2})\s*\.\s+(\S.*)$")
FAQAT_RAQAM = re.compile(r"^\s*(\d{1,2})\s*\.\s*$")
VARIANT = re.compile(r"^\s*([abdefgABCDE])\s*\)\s*(\S.*)$")
ONG_VARIANT = re.compile(r"^\s*(\d{1,2})\s*\)\s*(\S.*)$")
PARAGRAF = re.compile(r"^\s*(\d{1,3})\s*-\s*§|^\s*§\s*(\d{1,3})")
TOPSHIRIQ = re.compile(r"^\s*(\d{1,2})\s*-\s*topshiriq\.?\s*(.*)$", re.I)
VAZIFA_BOSH = re.compile(r"^\s*(Jumboqni yeching\.|Javob bering\.|Quyidagi savolga javob toping\.|"
                         r"Quyidagi topishmoqni toping[^.]*\.|Topishmoqda [^?]*\?|Masalani yeching\.)\s*(.*)$", re.I)
JUFT = re.compile(r"(juftlab yozing|juftlab|muvofiqlikni aniqlang|moslab yozing|mos keluvchi.*aniqlang)", re.I)
TARTIB = re.compile(r"(tartibini aniqlang|ketma-ketligini aniqlang|tartib bilan joylashtiring|ketma-ketlikda)", re.I)
KALIT_TEST = re.compile(r"Tasdiqlovchi javoblar\s*[:;]\s*(.+)", re.I)
KALIT_JUFT = re.compile(r"Juftlab yozish javoblari\s*[:;]\s*(.+)", re.I)
KALIT_TARTIB = re.compile(r"Tartibni aniqlovchi javoblar\s*[:;]\s*(.+)", re.I)
OXIR = re.compile(r"[?.!:;]\s*$")


@dataclass
class Atom:
    kind: str                         # QUESTION | TEST | MATCHING | SEQUENCE | TASK
    page: int
    no: str
    text: str
    options: dict = field(default_factory=dict)
    right: dict = field(default_factory=dict)       # moslashtirish o'ng ustuni
    key: str = ""
    key_evidence: str = ""
    paragraph: str = ""
    zone: str = ""
    flags: list = field(default_factory=list)


def _pnum(s: str) -> str:
    m = PARAGRAF.search(s or "")
    return (m.group(1) or m.group(2)) if m else ""


def savolmi(t: str) -> bool:
    t = t.strip()
    if len(t) < 8:
        return False
    if t.endswith("?"):
        return True
    if BUYRUQ.search(t):
        return True
    if t.endswith(".") and SOROQ.search(t) and len(t) < 220:
        return True
    return False


def _toza(s: str) -> str:
    s = s.replace("­", "").replace("­", "")
    s = re.sub(r"-\s+(?=[a-zа-я‘’'])", "", s) if re.search(r"\w-\s+[a-zа-я]", s) else s
    return re.sub(r"\s+", " ", s).strip()


def kalit_parse(s: str, juft: bool = False) -> dict:
    """«1b, 2d, 3a» → {'1':'b',...}; «a-2, b-1» → {'a':'2',...}."""
    out = {}
    if juft:
        for m in re.finditer(r"\b([a-g])\s*[-–]\s*(\d{1,2})", s):
            out[m.group(1)] = m.group(2)
        return out
    for m in re.finditer(r"(\d{1,2})\s*([a-g])\b", s):
        out[m.group(1)] = m.group(2)
    if not out:
        for m in re.finditer(r"\b([a-g])\s*[-–]\s*(\d{1,2})", s):
            out[m.group(1)] = m.group(2)
    if not out and re.fullmatch(r"\s*[a-g](\s*,\s*[a-g])+\s*\.?\s*", s):
        # «d, a, b.» — raqamsiz, tartib bo'yicha (manbadagi yozilishi)
        for k, h in enumerate(re.findall(r"[a-g]", s), 1):
            out[str(k)] = h
    return out


def ajrat(sahifalar: list[tuple[int, list[str]]]) -> list[Atom]:
    """sahifalar: [(pdf_bet, satrlar)] kitob tartibida. Kitob bo'yicha ketma-ket ishlaydi."""
    atoms: list[Atom] = []
    paragraf = ""
    zona = ""
    # oxirgi test / moslashtirish / tartib guruhlari (kalit bog'lash uchun)
    test_guruh: list[Atom] = []
    juft_guruh: list[Atom] = []
    tartib_guruh: list[Atom] = []
    for bet, satrlar in sahifalar:
        i = 0
        n = len(satrlar)
        kutilayotgan_raqamsiz: list[str] = []
        while i < n:
            s = satrlar[i].strip()
            if not s:
                i += 1
                continue
            m = PARAGRAF.search(s)
            if m and len(s) < 160:
                # sahifa tepasidagi/pastidagi takroriy sarlavha (running header) guruhni uzmaydi
                if 1 < i < n - 2:
                    yangi = _toza(s)
                    if _pnum(yangi) != _pnum(paragraf):
                        test_guruh, juft_guruh, tartib_guruh = [], [], []
                    paragraf = yangi
                elif not paragraf:
                    paragraf = _toza(s)
                i += 1
                continue
            low = s.lower()
            if re.search(r"savol\w* va topshiriq|bilimlaringizni|bilimingizni|mustaqil bajarish|nazorat savol", low):
                zona = _toza(s)[:80]
            # ---- kalit satrlari
            for rx, grp, tur in ((KALIT_TEST, test_guruh, "TEST"), (KALIT_JUFT, juft_guruh, "MATCHING"),
                                 (KALIT_TARTIB, tartib_guruh, "SEQUENCE")):
                km = rx.search(s)
                if km:
                    matn = km.group(1)
                    # satr keyingi qatorga o'tishi mumkin
                    if not re.search(r"\.\s*$", matn) and i + 1 < n and re.match(r"^\s*[\d a-g,\-–]+\.?\s*$", satrlar[i + 1]):
                        matn += " " + satrlar[i + 1]
                    kv = kalit_parse(matn, juft=(tur == "MATCHING"))
                    if tur == "TEST":
                        for a in grp:
                            if a.no in kv and not a.key:
                                a.key = kv[a.no]
                                a.key_evidence = f"p{bet}: «{_toza(km.group(0))[:90]}»"
                    elif grp:
                        a = grp[-1]
                        if not a.key:
                            a.key = ", ".join(f"{k}-{v}" for k, v in kv.items())
                            a.key_evidence = f"p{bet}: «{_toza(km.group(0))[:120]}»"
                    break
            else:
                km = None
            if km:
                i += 1
                continue
            # ---- topshiriq
            tm = TOPSHIRIQ.match(s)
            if tm:
                matn, j = _davom(satrlar, i, tm.group(2))
                atoms.append(Atom("TASK", bet, tm.group(1), _toza(matn), paragraph=paragraf, zone=zona))
                i = j
                continue
            vm = VAZIFA_BOSH.match(s)
            if vm:
                matn, j = _davom(satrlar, i, (vm.group(1) + " " + vm.group(2)).strip())
                atoms.append(Atom("TASK", bet, "", _toza(matn), paragraph=paragraf, zone=zona))
                i = j
                continue
            # ---- moslashtirish / tartib (sarlavha satri + a) … va 1) …)
            if JUFT.search(s) or TARTIB.search(s):
                rmj = RAQAMLI.match(s)
                stem, j = _davom(satrlar, i, rmj.group(2) if rmj else s)
                chap, ong, j = _ikki_ustun(satrlar, j)
                if len(chap) >= 2 and (len(ong) >= 2 or TARTIB.search(stem)):
                    kind = "SEQUENCE" if TARTIB.search(stem) else "MATCHING"
                    a = Atom(kind, bet, rmj.group(1) if rmj else "", _toza(stem), options=chap, right=ong,
                             paragraph=paragraf, zone=zona)
                    atoms.append(a)
                    (tartib_guruh if kind == "SEQUENCE" else juft_guruh).append(a)
                    i = j
                    continue
            # ---- ikki test bir satrda: «1. X: 2. Y:»
            ikki = re.match(r"^\s*(\d{1,2})\.\s+(.+?[:?])\s+(\d{1,2})\.\s+(.+?[:?])\s*$", s)
            if ikki:
                v1, j = _variantlar(satrlar, i + 1)
                v2, j2 = _variantlar(satrlar, j)
                if len(v1) >= 2 and len(v2) >= 2:
                    for no, st, vv in ((ikki.group(1), ikki.group(2), v1), (ikki.group(3), ikki.group(4), v2)):
                        a = Atom("TEST", bet, no, _toza(st), options=vv, paragraph=paragraf, zone=zona)
                        atoms.append(a)
                        test_guruh.append(a)
                    i = j2
                    continue
            # ---- ikki test ketma-ket satrda, variantlari navbatma-navbat (a,a,b,b,d,d)
            rm1 = RAQAMLI.match(s)
            if rm1 and i + 1 < n and rm1.group(2).rstrip().endswith(":"):
                rm2 = RAQAMLI.match(satrlar[i + 1].strip())
                if rm2 and rm2.group(2).rstrip().endswith(":") and int(rm2.group(1)) == int(rm1.group(1)) + 1:
                    v1, v2, j = {}, {}, i + 2
                    while j + 1 < n:
                        a1, a2 = VARIANT.match(satrlar[j].strip()), VARIANT.match(satrlar[j + 1].strip())
                        if a1 and a2 and a1.group(1) == a2.group(1) and a1.group(1).lower() not in v1:
                            v1[a1.group(1).lower()] = _toza(a1.group(2)).rstrip(";.")
                            v2[a2.group(1).lower()] = _toza(a2.group(2)).rstrip(";.")
                            j += 2
                        else:
                            break
                    if len(v1) >= 2:
                        for rmx, vv in ((rm1, v1), (rm2, v2)):
                            if rmx.group(1) == "1":
                                test_guruh = []
                            a = Atom("TEST", bet, rmx.group(1), _toza(rmx.group(2)), options=vv, paragraph=paragraf,
                                     zone=zona, flags=["TWIN_COLUMN_INTERLEAVED"])
                            atoms.append(a)
                            test_guruh.append(a)
                        i = j
                        continue
            # ---- raqamli satr
            rm = RAQAMLI.match(s)
            if rm:
                no = rm.group(1)
                matn, j = _davom(satrlar, i, rm.group(2))
                vv, j2 = _variantlar(satrlar, j)
                if len(vv) >= 2 and sum(1 for v in vv.values() if v.rstrip().endswith("?")) >= 2:
                    # a) b) — variant emas, kichik savollar (masala qismlari)
                    matn2 = matn + " " + " ".join(f"{k}) {v}" for k, v in vv.items())
                    atoms.append(Atom("QUESTION", bet, no, _toza(matn2), paragraph=paragraf, zone=zona,
                                      flags=["SUBQUESTIONS"]))
                    i = j2
                    continue
                if len(vv) >= 2 and (matn.rstrip().endswith((":", "?")) or savolmi(matn)):
                    if no == "1":
                        test_guruh = []          # yangi test guruhi
                    a = Atom("TEST", bet, no, _toza(matn), options=vv, paragraph=paragraf, zone=zona)
                    atoms.append(a)
                    test_guruh.append(a)
                    i = j2
                    continue
                if savolmi(matn):
                    atoms.append(Atom("QUESTION", bet, no, _toza(matn), paragraph=paragraf, zone=zona))
                    i = j
                    continue
                i += 1
                continue
            # ---- raqamsiz savol (raqamlar alohida satrda)
            if FAQAT_RAQAM.match(s):
                kutilayotgan_raqamsiz.append(FAQAT_RAQAM.match(s).group(1))
                i += 1
                continue
            if kutilayotgan_raqamsiz and savolmi(s) and not VARIANT.match(s):
                matn, j = _davom(satrlar, i, s)
                atoms.append(Atom("QUESTION", bet, kutilayotgan_raqamsiz.pop(0), _toza(matn), paragraph=paragraf,
                                  zone=zona, flags=["NUMBER_DETACHED_LAYOUT"]))
                i = j
                continue
            if s.endswith("?") and 15 <= len(s) <= 220 and _savol_zonasi(satrlar, i):
                matn, j = _davom(satrlar, i, s)
                atoms.append(Atom("QUESTION", bet, "", _toza(matn), paragraph=paragraf, zone=zona,
                                  flags=["UNNUMBERED"]))
                i = j
                continue
            i += 1
    return bol_inline(atoms)


def bol_inline(atoms: list[Atom]) -> list[Atom]:
    """«1. …? 2. …?» bitta satrda kelgan savollarni ajratadi (matn o'zgarmaydi, faqat bo'linadi)."""
    out = []
    for a in atoms:
        if a.kind != "QUESTION" or not re.search(r"[?.]\s+\d{1,2}[.,]\s+\S", a.text):
            out.append(a)
            continue
        parts = re.split(r"(?<=[?.])\s+(\d{1,2})[.,]\s+", a.text)
        first = Atom(a.kind, a.page, a.no, parts[0].strip(), paragraph=a.paragraph, zone=a.zone,
                     flags=a.flags + ["SPLIT_INLINE"])
        out.append(first)
        for k in range(1, len(parts) - 1, 2):
            t = parts[k + 1].strip()
            if savolmi(t):
                out.append(Atom(a.kind, a.page, parts[k], t, paragraph=a.paragraph, zone=a.zone,
                                flags=a.flags + ["SPLIT_INLINE"]))
    return out


def _savol_zonasi(satrlar: list[str], i: int) -> bool:
    """Raqamsiz ?-satr faqat boshqa savollar yonida bo'lsa (matn ichidagi ritorik savol emas)."""
    yon = satrlar[max(0, i - 3): i] + satrlar[i + 1: i + 4]
    return sum(1 for t in yon if t.strip().endswith("?") or FAQAT_RAQAM.match(t) or RAQAMLI.match(t)) >= 2


def _davom(satrlar: list[str], i: int, bosh: str, maks: int = 4) -> tuple[str, int]:
    """Savol matnini tugaguncha (terminal belgi) keyingi satrlar bilan to'ldiradi."""
    matn = bosh
    j = i + 1
    k = 0
    while not OXIR.search(matn) and j < len(satrlar) and k < maks:
        t = satrlar[j].strip()
        if not t or RAQAMLI.match(t) or VARIANT.match(t) or FAQAT_RAQAM.match(t) or PARAGRAF.search(t):
            break
        matn += " " + t
        j += 1
        k += 1
    return matn, j


def _variantlar(satrlar: list[str], j: int) -> tuple[dict, int]:
    vv: dict = {}
    kutil = "abdefg"
    while j < len(satrlar):
        t = satrlar[j].strip()
        m = VARIANT.match(t)
        if m and m.group(1).lower() in kutil and m.group(1).lower() not in vv and \
                kutil.index(m.group(1).lower()) == len(vv):
            vv[m.group(1).lower()] = _toza(m.group(2)).rstrip(";.")
            j += 1
            continue
        if vv and t and not VARIANT.match(t) and not RAQAMLI.match(t) and not OXIR.search(list(vv.values())[-1] + " ") \
                and len(t) < 80 and t[0].islower():
            last = list(vv)[-1]
            vv[last] = _toza(vv[last] + " " + t).rstrip(";.")
            j += 1
            continue
        break
    return vv, j


def _ikki_ustun(satrlar: list[str], j: int) -> tuple[dict, dict, int]:
    """Moslashtirish bloki: a) … (chap) va 1) … (o'ng), orasida 1–2 begona satr bo'lishi mumkin."""
    chap: dict = {}
    ong: dict = {}
    begona = 0
    kutil = "abdefgh"
    while j < len(satrlar) and begona <= 2:
        t = satrlar[j].strip()
        sp = re.match(r"^\s*([a-g]\)\s*.+?)\s+(\d{1,2}\)\s*\S.*)$", t)
        if sp and VARIANT.match(sp.group(1)) and ONG_VARIANT.match(sp.group(2)):
            mm, oo = VARIANT.match(sp.group(1)), ONG_VARIANT.match(sp.group(2))
            if mm.group(1).lower() not in chap:
                chap[mm.group(1).lower()] = _toza(mm.group(2)).rstrip(";.")
            ong[oo.group(1)] = _toza(oo.group(2)).rstrip(";.")
            j += 1
            continue
        m = VARIANT.match(t)
        o = ONG_VARIANT.match(t)
        m2 = re.match(r"^\s*([A-E])\s*\.\s*(\S.*)$", t)
        if m and m.group(1).lower() in kutil and m.group(1).lower() not in chap:
            chap[m.group(1).lower()] = _toza(m.group(2)).rstrip(";.")
        elif o:
            ong[o.group(1)] = _toza(o.group(2)).rstrip(";.")
        elif m2 and m2.group(1) not in chap:
            chap[m2.group(1)] = _toza(m2.group(2)).rstrip(";.")
        else:
            if chap or ong:
                begona += 1
            else:
                begona += 1
        j += 1
    # oxirgi begona satrlarni qaytarib beramiz
    k = j
    while k > 0 and begona > 0:
        t = satrlar[k - 1].strip()
        if VARIANT.match(t) or ONG_VARIANT.match(t):
            break
        k -= 1
        begona -= 1
    return chap, ong, k
