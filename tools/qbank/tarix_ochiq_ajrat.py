# -*- coding: utf-8 -*-
"""Tarix Milliy Sertifikat manbalaridan OCHIQ JAVOBLI savollarni ajratadi.

MANBADA QANDAY TURADI:

    37. XI asr boshlarida zaiflasha boshlagan Bolgariyani Vizantiya istilo qiladi.
    a) Bolgariya mustaqillikka erishgan vaqtda Vizantiya imperatori kim edi?
    Javob: a)__________ISAAK II ____________________________
    b) Bu (a) Vizantiya imperatori qaysi sulola vakili edi?
    Javob: b)__________ANGELLAR_____________________________

Javob manbaning O'ZIDA, chiziq ustiga yozilgan — to'qilmaydi.

NIMA UCHUN MATN OQIMI EMAS, JOYLASHUV. Bir betda test bo'limi IKKI
ustunli, ochiq bo'lim esa TO'LIQ ENLI turadi. Ustunga bo'lib o'qilganda
«Javob: a)» qatori o'z savolidan uzoqlashib, boshqa savol orasiga
tushib qolardi (sinovda: «a) Toxarlar…» → «31. asarlarni
moslashtiring…» → «Javob: a) GUPTALAR»). Shuning uchun har «Javob:»
qatori o'zidan YUQORIDAGI eng yaqin shu harfli qism-savol bilan
juftlanadi — ustunga qaralmaydi.

b) QISMI a) GA BOG'LIQ. «Bu (a) imperator qaysi sulola vakili edi?» —
a) ning javobisiz yechib bo'lmaydi. Shuning uchun b) savolining matniga
a) savoli va uning javobi KONTEKST sifatida qo'shiladi.

Bazaga hech narsa yozilmaydi.

Ishlatish:
    python tools/qbank/tarix_ochiq_ajrat.py --papka mavzularboyicha/tarix --json chiqish.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from tools.qbank.tarix_sariq_ajrat import DARSLIK_BELGISI, _kolontitulsiz  # noqa: E402

JAVOB = re.compile(r"^Javob\s*:?\s*([a-d])\)\s*(.*)$", re.IGNORECASE)
QISM = re.compile(r"^([a-d])\)\s*(.+)$")
KIRISH = re.compile(r"^(\d{1,3})\.\s*(.+)$")
# Chiziq ustidagi javob: «____ISAAK II ____» → «ISAAK II»
CHIZIQ_ICHI = re.compile(r"_+\s*([^_]+?)\s*_+")

# Kirish bilan qism-savol orasidagi eng katta masofa (punkt).
ENG_UZOQ = 260.0


@dataclass
class Ochiq:
    nomer: int
    qism: str
    kirish: str
    savol: str
    javob: str
    bet: int
    manba: str
    nuqson: str = ""


@dataclass
class _Qator:
    matn: str
    x0: float
    y0: float
    x1: float
    y1: float


def _bet_qatorlari(bet) -> list:
    """Betdagi qatorlar, FAQAT y bo'yicha tartibda (ustunga bo'linmaydi)."""
    guruh: dict = {}
    for w in bet.get_text("words"):
        guruh.setdefault((w[5], w[6]), []).append(w)
    qatorlar = []
    for sozlar in guruh.values():
        sozlar.sort(key=lambda w: w[0])
        qatorlar.append(_Qator(
            matn=" ".join(w[4] for w in sozlar).strip(),
            x0=min(w[0] for w in sozlar), y0=min(w[1] for w in sozlar),
            x1=max(w[2] for w in sozlar), y1=max(w[3] for w in sozlar)))
    qatorlar.sort(key=lambda q: (q.y0, q.x0))
    return qatorlar


def _javob_matni(qoldiq: str) -> str:
    """«__________ISAAK II ______» → «Isaak II»."""
    m = CHIZIQ_ICHI.search(qoldiq)
    xom = m.group(1) if m else qoldiq.strip("_ ").strip()
    xom = _kolontitulsiz(re.sub(r"\s+", " ", xom)).strip(" .;,")
    return _chiroyli(xom)


def _chiroyli(javob: str) -> str:
    """Manbada javob BOSH HARFDA yozilgan — ekranda odatiy yozuvda chiqsin.

    O'quvchi xato qilganda to'g'ri javob ko'rsatiladi; «ANGELLAR» emas,
    «Angellar». Solishtirish katta-kichik harfga sezgir emas
    (`mock_engine.ochiq_javob_togrimi`), shuning uchun bu kalitni
    buzmaydi.

    Qisqartmalar (AQSH, BMT, SSSR) va rim raqamlari (II, XIV) o'zgarmaydi.
    """
    if not javob or not javob.isupper():
        return javob

    def soz(s: str) -> str:
        if re.fullmatch(r"[IVXLCDM]+", s):          # rim raqami
            return s
        if len(s) <= 4 and s.isalpha():             # qisqartma
            return s
        return s[:1] + s[1:].lower()

    return " ".join(soz(s) for s in javob.split())


def ajrat(yol: Path) -> list:
    hj = fitz.open(yol)
    manba = str(yol.relative_to(ILDIZ)) if ILDIZ in yol.parents else yol.name
    natija: list[Ochiq] = []

    for bet_nomer, bet in enumerate(hj, 1):
        qatorlar = _bet_qatorlari(bet)
        for i, q in enumerate(qatorlar):
            jm = JAVOB.match(q.matn)
            if not jm:
                continue
            harf, qoldiq = jm.group(1).lower(), jm.group(2)
            javob = _javob_matni(qoldiq)

            # Yuqoriga qarab: shu harfli qism-savol, undan yuqorida kirish.
            qism_i = None
            for j in range(i - 1, -1, -1):
                if JAVOB.match(qatorlar[j].matn):
                    continue
                qm = QISM.match(qatorlar[j].matn)
                if qm and qm.group(1).lower() == harf:
                    qism_i = j
                    break
            if qism_i is None:
                natija.append(Ochiq(0, harf, "", "", javob, bet_nomer, manba,
                                    nuqson="qism-savol topilmadi"))
                continue

            # Qism-savol bir necha qatorga cho'zilishi mumkin — «Javob:» gacha.
            savol = " ".join(qatorlar[k].matn for k in range(qism_i, i)
                             if not JAVOB.match(qatorlar[k].matn))
            savol = QISM.sub(r"\2", savol, count=1).strip()

            kirish_i = None
            for j in range(qism_i - 1, -1, -1):
                if KIRISH.match(qatorlar[j].matn):
                    kirish_i = j
                    break
            nomer, kirish = 0, ""
            nuqson = ""
            if kirish_i is None:
                nuqson = "kirish matni topilmadi"
            elif qatorlar[qism_i].y0 - qatorlar[kirish_i].y1 > ENG_UZOQ:
                nuqson = "kirish qism-savoldan juda uzoq"
            else:
                km = KIRISH.match(qatorlar[kirish_i].matn)
                nomer = int(km.group(1))
                # Kirish: raqamli qatordan birinchi qism-savolgacha,
                # oraliqdagi boshqa qism va javob qatorlarisiz.
                bolak = [km.group(2)]
                for k in range(kirish_i + 1, qism_i):
                    t = qatorlar[k].matn
                    if QISM.match(t) or JAVOB.match(t):
                        break
                    bolak.append(t)
                kirish = " ".join(bolak).strip()

            if not javob:
                nuqson = nuqson or "javob bo'sh"
            natija.append(Ochiq(nomer, harf, _kolontitulsiz(kirish),
                                _kolontitulsiz(savol), javob, bet_nomer,
                                manba, nuqson))
    hj.close()
    return _b_ga_kontekst(natija)


def _b_ga_kontekst(ochiqlar: list) -> list:
    """b) savoliga a) savoli va javobini qo'shadi.

    «Bu (a) Vizantiya imperatori qaysi sulola vakili edi?» — a)
    javobisiz yechib bo'lmaydi. Kontekst qo'shilmasa savol mustaqil
    emas va bankda ma'nosiz bo'lib qoladi.
    """
    a_lar = {(o.manba, o.nomer): o for o in ochiqlar
             if o.qism == "a" and not o.nuqson and o.nomer}
    for o in ochiqlar:
        if o.qism != "b" or o.nuqson:
            continue
        if not re.search(r"\(a\)|\ba\)|ushbu|bu ", o.savol, re.IGNORECASE):
            continue
        a = a_lar.get((o.manba, o.nomer))
        if a is None:
            o.nuqson = "b) a) ga bog'liq, lekin a) topilmadi"
            continue
        o.kirish = f"{o.kirish} {a.savol} — {a.javob}.".strip()
        o.savol = re.sub(r"\s*\(a\)\s*", " ", o.savol).strip()
    return ochiqlar


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", nargs="?")
    p.add_argument("--papka")
    p.add_argument("--json")
    a = p.parse_args()

    if a.pdf:
        yollar = [Path(a.pdf)]
    elif a.papka:
        yollar = [y for y in sorted(Path(a.papka).rglob("*.pdf"))
                  if not any(d in str(y).lower() for d in DARSLIK_BELGISI)]
    else:
        p.error("pdf yoki --papka kerak")

    hammasi = []
    for y in yollar:
        try:
            o = ajrat(y)
        except Exception as e:
            print(f"  ! {y.name}: {type(e).__name__}: {e}")
            continue
        if not o:
            continue
        yaroqli = sum(1 for x in o if not x.nuqson)
        print(f"{yaroqli:4}/{len(o):<4} {y.name[:64]}")
        hammasi += o

    yaroqli = [x for x in hammasi if not x.nuqson]
    nuqsonlar: dict = {}
    for x in hammasi:
        if x.nuqson:
            nuqsonlar[x.nuqson] = nuqsonlar.get(x.nuqson, 0) + 1
    print(f"\nJAMI: {len(yaroqli)} yaroqli / {len(hammasi)}")
    print("Nuqsonlar:", nuqsonlar)
    if a.json:
        Path(a.json).write_text(json.dumps([asdict(x) for x in hammasi],
                                           ensure_ascii=False, indent=1),
                                encoding="utf-8")
        print("Yozildi:", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
