# -*- coding: utf-8 -*-
"""Agentlar ko'chirgan JSON fayllarni yangi bazaga import qiladi.

Import paytida HAR savol darvozadan o'tadi. Darvozadan o'tmagan savol
bazaga YOZILADI, lekin `holat` maydonida sababi bilan belgilanadi --
yo'qotib qo'ymaslik uchun. Faqat `holat='tayyor'` bo'lganlari
hujjatga chiqadi.

    python tools/materials/yangibaza_import.py fayl1.json fayl2.json
    python tools/materials/yangibaza_import.py --hammasi

`bet` KODLARI. Bazada savol `(manba_id, manba_bet, manba_raqam)` bilan
yagona ataladi. DTM kitobida `bet` -- PDF varaq indeksi. Boshqa
to'plamlarda varaq tushunchasi yo'q, shuning uchun `bet` manba
ichidagi BO'LIM kodi bo'ladi. To'qnashmasligi uchun oraliqlar
taqsimlangan:

    1..999      DTM 2019 kitobining varaqlari
    11..410     Ruziyev / «Bo'limlar bo'yicha Nazorat testlar»
                (fayl kodi nuqtasiz: 1.1 -> 11, 4.10 -> 410)
    411..999    Ruziyev / o'sha papkadagi yakka fayllar
                (499 = `optika test.pdf`)
    1100..1399  Ruziyev / «Mavzular bo'yicha testlar»
                (1100+N mexanika, 1200+N molekulyar, 1300+N elektr)
    2000..2099  Ruziyev / «Fizika Mock testlar» (2000 + variant raqami)
    3000..3999  Innova to'plami 2023 (3000 + bo'lim raqami)
    4000..4999  Usmonov test to'plami (4000 + paragraf raqami)

Yangi to'plam qo'shilsa shu ro'yxatga yangi oraliq yoziladi --
oraliqlar kesishmasa `bet`+`raqam` juftligi o'z-o'zidan yagona
bo'lib qoladi.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manbalar import manba_nomi, manba_yoli  # noqa: E402
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")

# ── Darvoza qoidalari ───────────────────────────────────────────
# Har biri ilgari tayyor PDF da ko'rilgan HAQIQIY nuqsonni tutadi.

YOQ_GLIF = "₀₁₂₃₄₅₆₇₈₉ₙₓ⁰¹²³⁴⇒≈≤≥✓≠∞∑÷↔"

QOIDALAR = [
    ("shriftda yo'q belgi", re.compile("[" + YOQ_GLIF + "]")),
    ("xom sqrt( / ildiz(", re.compile(r"(?<!\\)\b(?:sqrt|ildiz)\s*\(")),
    ("yulduzcha ko'paytirish", re.compile(r"[\w)]\s*\*\s*[\w(]")),
    ("egri apostrof / backtick", re.compile(r"[‘’ʻʼ′‟´]|(?<!\\)`")),
    ("egri qo'shtirnoq", re.compile(r"[“”„]")),
    ("gradus o'rniga nol", re.compile(r"\d\s*\$?\s*\^\s*\{?0\}?(?![\d}])")),
    ("xom m/s2", re.compile(r"m/s\^?2(?![\d}])")),
    ("ildiz ichida $", re.compile(r"\\sqrt\{[^}]*\$")),
    ("o'nlik nuqta", re.compile(r"\d\.\d")),
    ("tan/cot", re.compile(r"\\?\b(?:tan|cot|arctan|arccot)\b")),
    # `%` LaTeX da izoh boshlaydi -- qatorning qolgani, shu jumladan
    # `\juft{}` ning yopuvchi qavsi ham yo'qoladi va hujjat yarim
    # bo'lib qoladi («File ended while scanning use of \juft»).
    ("ekranlanmagan %", re.compile(r"(?<!\\)%")),
    ("ekranlanmagan &", re.compile(r"(?<!\\)&")),
    ("ekranlanmagan #", re.compile(r"(?<!\\)#")),
    # `\tg`, `\ctg` preambulada `\DeclareMathOperator` bilan aniqlangan.
    # `\mathrm{tg}` -- o'sha narsaning ikkinchi yozuvi; bir narsaning
    # ikki yozuvi vaqt o'tib bir-biridan uzoqlashadi.
    ("`\\mathrm{tg}` o'rniga `\\tg`",
     re.compile(r"\\mathrm\{(?:arc)?c?tg\}")),
]


def matn_darvoza(*bolaklar: str) -> list[str]:
    """Berilgan matn bo'laklarini qoidalar bo'yicha tekshiradi."""
    butun = "\n".join(b for b in bolaklar if b)
    # TikZ ichida `*` va o'nlik nuqta o'rinli -- chizmani chiqaramiz
    tekshir = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
                     " ", butun, flags=re.S)
    yomon = [nom for nom, rx in QOIDALAR if rx.search(tekshir)]
    if butun.count("$") % 2:
        yomon.append("$ muvozanatda emas")
    if qavs_balansi(butun):
        yomon.append("{ } muvozanatda emas")
    return yomon


def qavs_balansi(s: str) -> int:
    """Ekranlanmagan `{` va `}` farqi. Nolga teng bo'lmasa -- nuqson."""
    balans = 0
    for i, c in enumerate(s):
        if i and s[i - 1] == "\\":
            continue
        if c == "{":
            balans += 1
        elif c == "}":
            balans -= 1
    return balans


def _manba_id(db, nom: str) -> int:
    """Manba id si -- ro'yxatda bo'lmasa qo'shiladi."""
    r = db.execute("SELECT id FROM manbalar WHERE nom = ?", (nom,)).fetchone()
    if r:
        return r["id"]
    db.execute("INSERT INTO manbalar (nom, yol) VALUES (?, ?)",
               (nom, manba_yoli(nom)))
    db.commit()
    print(f"  yangi manba qo'shildi: {nom}")
    return db.execute("SELECT id FROM manbalar WHERE nom = ?",
                      (nom,)).fetchone()["id"]


def import_qil(fayllar: list[Path], majburiy_manba: str | None = None,
               manba_yol: str | None = None, quruq: bool = False) -> None:
    """Manba HAR SAVOL uchun `bet` dan aniqlanadi (`manbalar.py`).

    Agent bitta faylga bir necha to'plamdan savol yig'ishi tabiiy --
    mavzuni to'ldirish uchun. Ilgari butun faylga bitta manba
    yozilardi va Innova/Usmonov savollari «Ruziyev» bo'lib qolardi.

    `majburiy_manba` berilsa hammasi o'shanga yoziladi (DTM kitobi
    kabi bitta manbadan kelgan fayllar uchun).

    `quruq=True` -- bazaga yozilmaydi, faqat darvoza natijasi.
    """
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    manba_kesh: dict[str, int] = {}

    sanoq = Counter()
    nuqsonlar = Counter()
    manbalar_sanoq = Counter()
    for fayl in fayllar:
        if not fayl.exists():
            print(f"  ?  topilmadi: {fayl.name}")
            continue
        try:
            savollar = json.loads(fayl.read_text(encoding="utf-8"))
        except ValueError as x:
            print(f"  XATO  {fayl.name}: JSON o'qilmadi -- {x}")
            continue

        for s in savollar:
            nom = majburiy_manba or manba_nomi(int(s.get("bet", 0)))
            if nom not in manba_kesh:
                manba_kesh[nom] = _manba_id(db, nom)
            manba_id = manba_kesh[nom]
            manbalar_sanoq[nom] += 1
            bolaklar = [s.get("matn", ""), s.get("a", ""), s.get("b", ""),
                        s.get("c", ""), s.get("d", ""),
                        "\n".join(s.get("yechim") or [])]
            yomon = matn_darvoza(*bolaklar)
            chizma_kerak = bool(s.get("chizma_shart"))
            shakl = s.get("shakl")

            if s.get("shubha"):
                holat = "shubha"
            elif chizma_kerak and not shakl:
                holat = "chizmasiz"
            elif yomon:
                holat = "nuqsonli"
            else:
                holat = "tayyor"

            for y in yomon:
                nuqsonlar[y] += 1
            sanoq[holat] += 1

            if quruq:
                continue
            db.execute("""
                INSERT OR REPLACE INTO savollar
                  (manba_id, manba_bet, manba_raqam, matn, variant_a,
                   variant_b, variant_c, variant_d, javob, yechim, shakl,
                   daraja, chizma_shart, holat, darvoza, izoh,
                   bolim, qism_mavzu)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (manba_id, s.get("bet", 0), s.get("raqam"), s.get("matn"),
                 s.get("a"), s.get("b"), s.get("c"), s.get("d"),
                 s.get("javob"), "\n".join(s.get("yechim") or []), shakl,
                 s.get("daraja", 3), int(chizma_kerak), holat,
                 "; ".join(yomon) if yomon else None,
                 s.get("shubha") or s.get("izoh"),
                 s.get("bolim"), s.get("qism_mavzu")))
        print(f"  ok  {fayl.name}: {len(savollar)} savol")
    if quruq:
        db.rollback()
    else:
        db.commit()

    print(f"\n{'HOLAT':<16}{'SONI':>6}")
    for h, n in sanoq.most_common():
        print(f"{h:<16}{n:>6}")
    if nuqsonlar:
        print(f"\n{'DARVOZA NUQSONI':<32}{'SONI':>6}")
        for n, k in nuqsonlar.most_common():
            print(f"{n:<32}{k:>6}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fayllar", nargs="*")
    p.add_argument("--hammasi", action="store_true",
                   help="scratchpad dagi barcha *_[0-9]*.json")
    p.add_argument("--manba", default=None,
                   help="hamma savolni shu manbaga yozish "
                        "(odatda kerak emas -- manba `bet` dan aniqlanadi)")
    p.add_argument("--quruq", action="store_true",
                   help="bazaga yozmasdan faqat darvozadan o'tkazish")
    p.add_argument("--manba-yol", default=None,
                   help="yangi manba fayl yo'li -- ro'yxatda yo'q bo'lsa qo'shiladi")
    a = p.parse_args()
    if a.hammasi:
        fayllar = sorted(ISH.glob("*_[0-9]*.json"))
    else:
        fayllar = [Path(f) if Path(f).is_absolute() else ISH / f
                   for f in a.fayllar]
    if not fayllar:
        print("import qilinadigan fayl yo'q")
        return 0
    import_qil(fayllar, a.manba, a.manba_yol, a.quruq)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
