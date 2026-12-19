# -*- coding: utf-8 -*-
"""Hujjatga TUSHADIGAN misollarni sifat bo'yicha tekshiradi.

Generator olti darvozadan o'tgan savollarnigina oladi (`bank_misollari`).
Bu skript aynan o'sha to'plamni oladi va darvozalar QAMRAMAYDIGAN
nuqsonlarni qidiradi:

  1. YECHIM     -- yechim bormi (bazadagi izoh yoki
                   `materials/yechimlar/topic-N.json` dagi qadamlar)
                   va u shunchaki "Javob: B" emasmi.
  2. JAVOB      -- `answer_key` variantlar ichida bormi.
  3. MOSLIK     -- yechim oxiridagi SON javob variantidagi songa
                   mos keladimi. Mos kelmasa -- javob kaliti yoki
                   yechim xato (LaTeX xato bermaydi, ko'zga ham
                   tashlanmaydi).
  4. MATN       -- ko'rinmas boshqaruv belgisi, kesilgan savol,
                   muvozanatsiz `$`/`{}`.
  5. CHIZMA     -- TikZ kodi buzuq emasmi (`\\begin`/`\\end` juftligi).

Ishlatish:
    venv/Scripts/python.exe tools/materials/misol_qc.py 267 268
    ... --batafsil     (har nuqsonga 5 tagacha misol id si)
    ... --tuzat        (avtomatik tuzatib bo'ladiganlarini tuzatadi)
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIMLAR = ILDIZ / "materials" / "yechimlar"

sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
import qollanma  # noqa: E402

_BOSHQARUV = re.compile("[" + chr(0) + "-" + chr(8) + chr(11) + chr(12)
                        + chr(14) + "-" + chr(31) + chr(127) + "]")
_KESILGAN = re.compile(r"[,(]\s*$")
_SON = re.compile(r"-?\d+(?:[.,]\d+)?")
_FAQAT_JAVOB = re.compile(r"^\s*javob\s*[:\-]?\s*[ABCD]?\s*[.)]?\s*$", re.I)

HARFLAR = ("A", "B", "C", "D")


def _muvozanat(matn: str) -> str | None:
    t = matn.replace(r"\$", "").replace(r"\{", "").replace(r"\}", "")
    if t.count("$") % 2:
        return "toq `$`"
    if t.count("{") != t.count("}"):
        return "qavslar teng emas"
    if t.count(r"\begin{tikzpicture}") != t.count(r"\end{tikzpicture}"):
        return "tikzpicture yopilmagan"
    return None


def _sonlar(matn: str) -> list[float]:
    """Matndagi sonlar (vergul ham kasr ajratgichi sifatida)."""
    chiqdi = []
    for s in _SON.findall(matn or ""):
        try:
            chiqdi.append(float(s.replace(",", ".")))
        except ValueError:
            pass
    return chiqdi


# `\\dfrac{1}{3}`, `\\dfrac13`, `\\tfrac{5}{6}` -- kasr yozuvlari.
# Ularni qiymatga aylantirmasak, `\\dfrac13` "13" deb
# o'qiladi va tekshiruv yolg'on ogohlantirish beradi.
_KASR_QAVS = re.compile(
    r"\\[dt]?frac\{(-?\d+)\}\s*\{(\d+)\}")
_KASR_QISQA = re.compile(r"\\[dt]?frac(-?\d)(\d)")
# `\\dfrac{31}9` va `\\dfrac3{4}` -- aralash yozuv.
_KASR_ARALASH = re.compile(
    r"\\[dt]?frac(?:\{(-?\d+)\}|(-?\d))(?:\{(\d+)\}|(\d))")


def _kasrlar(matn: str) -> list:
    """Matndagi kasrlarning son qiymatlari."""
    chiqdi = []
    juftlar = []
    for a1, a2, b1, b2 in _KASR_ARALASH.findall(matn or ""):
        juftlar.append((a1 or a2, b1 or b2))
    for a, b in juftlar:
            try:
                if float(b):
                    chiqdi.append(float(a) / float(b))
            except ValueError:
                pass
    return chiqdi


def _javob_harfi(izoh: str) -> str | None:
    """Yechim matnidagi "Javob: C" ko'rinishidagi harf."""
    topilgan = re.findall(r"[Jj]avob\s*[:\-]?\s*([ABCD])", izoh or "")
    return topilgan[-1] if topilgan else None


def _normalla(matn: str) -> str:
    """Sonlarni taqqoslashdan oldin yozuvni bir xillashtiradi.

    Manbada bir xil son turlicha yoziladi: `- 300` (bo'shliqli ishora),
    `38 880` (razryad bo'shlig'i), `−173` (tipografik minus),
    `10⁶` (yuqori indeks). Ularni tenglashtirmasak, tekshiruv
    yolg'on ogohlantirish beradi (2026-08-23).
    """
    matn = (matn or "").replace("−", "-").replace("–", "-")
    matn = matn.replace("{,}", ",").replace("{.}", ".")
    for belgi, raqam in (("⁰", "0"), ("¹", "1"), ("²", "2"),
                         ("³", "3"), ("⁴", "4"), ("⁵", "5"),
                         ("⁶", "6"), ("⁷", "7"), ("⁸", "8"),
                         ("⁹", "9")):
        matn = matn.replace(belgi, raqam)
    matn = re.sub(r"(?<=\d)[\s  ]+(?=\d)", "", matn)
    return re.sub(r"-\s+(?=\d)", "-", matn)


# Javob FORMULA yoki ro'yxat bo'lsa sonlarni taqqoslash ma'nosiz:
# `h=R(√n-1)`, `y=x-9`, `1,4,5,6`.
_FORMULA = re.compile(r"[=√^]|[A-Za-z]{1,2}\s*[−+*/-]|\d\s*,\s*\d\s*,")


def _qiymat_izohda_bormi(izoh: str, javob_matni: str) -> bool | None:
    """Javob varianti sonining O'ZI yechim matnida uchraydimi?

    Butun izoh bo'ylab qidiriladi: yechim oxirida ko'pincha chalg'ituvchi
    variantlar izohlanadi, shuning uchun faqat oxirgi songa qarash
    XATO xulosa beradi (723 ta yolg'on ogohlantirish shundan chiqqan).
    """
    if _FORMULA.search(javob_matni or ""):
        return None
    # `45872; 35472` -- bir nechta javobdan iborat ro'yxat.
    if ";" in (javob_matni or ""):
        return None
    javob_sonlari = (_kasrlar(javob_matni)
                     or _sonlar(_normalla(javob_matni)))
    if not javob_sonlari:
        return None
    izoh_sonlari = (_sonlar(_normalla(izoh))
                    + _kasrlar(izoh))
    if not izoh_sonlari:
        return None
    for s in javob_sonlari:
        for x in izoh_sonlari:
            katta = max(abs(s), abs(x)) or 1.0
            if abs(s - x) / katta < 0.02:
                return True
            for k in (10 ** n for n in (-6, -4, -3, -2, -1, 1, 2, 3, 4, 6)):
                if abs(s - x * k) / (abs(s) or 1.0) < 0.02:
                    return True
    return False


# ── Chizma tekshiruvi ──
_MAKROS = re.compile(r"\\([a-zA-Z]+)")
_RASM = re.compile(
    r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")

# Chizma makroslari shu prefikslar bilan boshlanadi -- LaTeX ning
# o'z buyruqlarini (`\\par`, `\\textbf`) tekshirmaymiz.
_CHIZMA_PREFIKS = ("grafik", "fz", "tolqin", "poyezd", "tormoz",
                   "bosqich", "borish", "daryo", "uchrashuv",
                   "torNuqta", "torVektor", "kubQirra", "shkala")


def _mavjud_makroslar() -> set:
    """`materials/tikz/*.tex` da e'lon qilingan buyruq nomlari."""
    nomlar = set()
    for yol in (ILDIZ / "materials" / "tikz").glob("*.tex"):
        matn = yol.read_text(encoding="utf-8", errors="replace")
        nomlar |= set(re.findall(
            r"\\newcommand\{\\([a-zA-Z]+)\}", matn))
    return nomlar


def chizma_nuqsonlari(tana: str, mavjud: set) -> list:
    """Chizmadagi aniq nuqsonlar: yo'q makros, yo'q rasm fayli."""
    xatolar = []
    if "\\shakl" not in tana and "tikzpicture" not in tana:
        return xatolar
    for nom in sorted(set(_MAKROS.findall(tana))):
        if nom.startswith(_CHIZMA_PREFIKS) and nom not in mavjud:
            xatolar.append("noma'lum makros: " + nom)
    for rasm in _RASM.findall(tana):
        if not (ILDIZ / rasm).exists():
            xatolar.append("rasm fayli yo'q: " + rasm)
    return xatolar


def tekshir(db, topic_id: int, yechimlar: dict) -> dict:
    nuqson: dict[str, list] = defaultdict(list)
    usullar = [r[0] for r in db.execute(
        "SELECT mt.id FROM method_types mt JOIN subtopics st "
        "ON st.id = mt.subtopic_id WHERE st.topic_id=?", (topic_id,))]

    mavjud = _mavjud_makroslar()
    korilgan = set()
    for mid in usullar:
        for r in qollanma.bank_misollari(db, mid):
            qid = r["id"]
            if qid in korilgan:
                continue
            korilgan.add(qid)
            tana = (r["latex_body"] or "").strip()

            if _BOSHQARUV.search(tana):
                nuqson["ko'rinmas boshqaruv belgisi"].append(qid)
            xato = _muvozanat(tana)
            if xato:
                nuqson["matematika muvozanatda emas (%s)" % xato].append(qid)
            savol = tana.split("\\par")[0].strip()
            if _KESILGAN.search(savol):
                nuqson["savol kesilgan"].append(qid)
            for x in chizma_nuqsonlari(tana, mavjud):
                nuqson["chizma -- " + x].append(qid)

            variantlar = json.loads(r["options_json"] or "{}")
            if r["answer_key"] not in variantlar:
                nuqson["javob varianti yo'q"].append(qid)
                continue

            izoh = (r["answer_explanation"] or "").strip()
            qadamlar = yechimlar.get(str(qid))
            if not izoh and not qadamlar:
                nuqson["yechim yo'q"].append(qid)
            elif not qadamlar and _FAQAT_JAVOB.match(izoh):
                nuqson["yechim faqat javobni takrorlaydi"].append(qid)
            elif (not qadamlar and len(izoh) < 25
                  and not any(x in izoh for x in
                              ("=", "<", ">", "Rightarrow"))):
                nuqson["yechim juda qisqa"].append(qid)

            matn = " ".join(qadamlar) if qadamlar else izoh
            harf = _javob_harfi(matn)
            if harf and harf != r["answer_key"]:
                nuqson["yechimdagi javob harfi BOSHQA"].append(qid)
            elif _qiymat_izohda_bormi(
                    matn, str(variantlar[r["answer_key"]])) is False:
                nuqson["javob qiymati yechimda uchramaydi"].append(qid)

    return {"jami": len(korilgan), "nuqson": nuqson}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("topiclar", nargs="+", type=int)
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--batafsil", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect("file:%s?mode=ro" % a.baza, uri=True)
    db.row_factory = sqlite3.Row

    umumiy = Counter()
    jami = 0
    for tid in a.topiclar:
        yol = YECHIMLAR / ("topic-%d.json" % tid)
        yechimlar = {}
        if yol.exists():
            yechimlar = json.loads(yol.read_text(encoding="utf-8")).get(
                "yechimlar", {})
        n = tekshir(db, tid, yechimlar)
        jami += n["jami"]
        buzuq = sum(len(v) for v in n["nuqson"].values())
        print("== topic %d: %d misol olinadi, %d nuqson" % (tid, n["jami"], buzuq))
        for nom, ro in sorted(n["nuqson"].items(), key=lambda x: -len(x[1])):
            umumiy[nom] += len(ro)
            qator = "   %-40s %4d" % (nom, len(ro))
            if a.batafsil:
                qator += "  id: " + ", ".join(str(i) for i in ro[:5])
            print(qator)

    print("\n=== JAMI: %d misol" % jami)
    for nom, n in umumiy.most_common():
        print("   %-40s %4d" % (nom, n))
    if not umumiy:
        print("   nuqson topilmadi")


if __name__ == "__main__":
    main()
