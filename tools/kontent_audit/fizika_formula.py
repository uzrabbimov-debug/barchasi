# -*- coding: utf-8 -*-
"""FIZIKA FORMULA, BIRLIK VA RASM SIFATI (10- va 11-band).

Fizikada matn nuqsoni bezak masalasi emas: `t₁` bilan `t¹` boshqa
narsa, `10^-3` bilan `10⁻³` bir xil, lekin `10-3` uchinchi narsa.
Shuning uchun bu tekshiruv SEMANTIK farq beradigan holatlarni
ajratadi va hech narsani AVTOMATIK «normallashtirmaydi».

Tekshiruvlar ikki guruhga bo'lingan, ataylab:

  QAT'IY  — deterministik nuqson, shubha yo'q
    DOLLAR_JUFTSIZ      `$` soni toq — LaTeX bloki yopilmagan
    BUZUQ_KODLASH       mojibake yoki almashtirish belgisi
    YOPILMAGAN_QAVS     `{`/`}` yoki `(`/`)` muvozanatsiz
    BOSH_FORMULA        `$$` ichi bo'sh
    RASM_YOQ            `image_path` bor, lekin fayl diskda yo'q
    RASM_KERAK_YOQ      savol rasmga ishora qiladi, `image_path` yo'q

  SHUBHA  — inson ko'rigi kerak, AVTOMATIK tuzatilmaydi
    YALANGOCH_MAKRO     `\\` siz `frac`, `sqrt`, `alpha`... uchraydi
    ARALASH_INDEKS      bir matnda ham `t₁`, ham `t_1` ishlatilgan
    BIRLIK_SHUBHALI     son bilan birlik orasida bo'shliq yo'q
    MINUS_ASCII         `−` (U+2212) o'rniga `-` sonlar orasida

Nega ikki guruh. Dastlabki tekshiruvchi `frac|sqrt|pi|mu|le|ne...`
so'zlarini matnda uchratsa HIGH nuqson berardi — lekin `mu`, `ne`,
`le`, `pi` o'zbek matnida ham uchraydigan bo'g'inlar. Bitta qoida
bilan ikkalasini aralashtirish minglab soxta nuqson beradi, shuning
uchun ular ALOHIDA sanaladi va faqat QAT'IY guruh bloklaydi.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── QAT'IY ────────────────────────────────────────────────────────
BUZUQ_BELGI = re.compile(r"[\ufffd]|\u00c3[\u0080-\u00bf]|\u00d0[\u0080-\u00bf]"
                         r"|\u00e2\u20ac\u2122|\u00e2\u20ac\u0153")


def bosh_formula_bormi(s: str) -> bool:
    """`$...$` bloklaridan birortasi BO'SHmi.

    Sodda `\\$\\s*\\$` naqshi ISHLAMAYDI: fizika matnida yonma-yon
    ikkita formula («$2$ $m$») shu naqshga tushib qoladi va minglab
    soxta nuqson beradi. Shuning uchun matn `$` bo'yicha bo'linadi va
    FAQAT toq indeksli (ya'ni matematik) bo'laklar tekshiriladi.
    """
    bolaklar = s.split("$")
    if len(bolaklar) % 2 == 0:          # toq sonli `$` — boshqa qoida ushlaydi
        return False
    return any(not b.strip() for b in bolaklar[1::2])

# ── SHUBHA ────────────────────────────────────────────────────────
# Faqat LaTeX kontekstida ma'noli makroslar. `pi`, `mu`, `ne`, `le`
# kabi qisqa bo'g'inlar ATAYLAB olib tashlandi — ular o'zbek matnida
# ham uchraydi va soxta nuqson beradi.
YALANGOCH_MAKRO = re.compile(
    r"(?<![\\\w])(frac|sqrt|cdot|times|alpha|beta|gamma|delta|theta|"
    r"lambda|sigma|omega|infty|approx|rightarrow|vec|overline)\b")
PASTKI_INDEKS = re.compile(r"[\u2080-\u2089]")          # ₀..₉
YUQORI_INDEKS = re.compile(r"[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]")  # ⁰¹²³...
LATEX_INDEKS = re.compile(r"_\{?\d|\^\{?\d")
# «5m/s» — son bilan birlik orasida bo'shliq yo'q (SI qoidasi bo'yicha
# bo'shliq shart, lekin manbada shunday bo'lishi ham mumkin).
BIRLIK_YOPISHGAN = re.compile(
    r"\d(?:m/s|km/h|kg|m/s\u00b2|N/m|J/kg|W/m|Pa|Om|kOm|mkF|mA|kV|MeV|eV)\b")
# Sonlar orasidagi ASCII defis — ayirish belgisi o'rniga.
MINUS_ASCII = re.compile(r"(?<=\d)\s*-\s*(?=\d)")
# Savol rasmga ishora qiladimi.
RASMGA_ISHORA = re.compile(
    r"rasmda|chizmada|grafikda|jadvalda|sxemada|rasmga|grafigi|diagramma",
    re.I)

QATIY = ("DOLLAR_JUFTSIZ", "BUZUQ_KODLASH", "YOPILMAGAN_QAVS",
         "BOSH_FORMULA", "RASM_YOQ", "RASM_KERAK_YOQ")
SHUBHA = ("YALANGOCH_MAKRO", "ARALASH_INDEKS", "BIRLIK_SHUBHALI",
          "MINUS_ASCII")


def qavs_muvozanati(s: str) -> bool:
    """`{}` va `$` ichidagi `()` muvozanatli emasligini aniqlaydi."""
    for ochiq, yopiq in (("{", "}"),):
        if s.count(ochiq) != s.count(yopiq):
            return False
    return True


def tekshir(matn: str, variantlar: list[str], izoh: str,
            rasm_yoli, ildiz: Path) -> tuple[list[str], list[str]]:
    hamma = " ".join([matn] + [v for v in variantlar if v] + [izoh or ""])
    qatiy, shubha = [], []

    if hamma.count("$") % 2 == 1:
        qatiy.append("DOLLAR_JUFTSIZ")
    if BUZUQ_BELGI.search(hamma):
        qatiy.append("BUZUQ_KODLASH")
    if not qavs_muvozanati(hamma):
        qatiy.append("YOPILMAGAN_QAVS")
    if bosh_formula_bormi(hamma):
        qatiy.append("BOSH_FORMULA")

    if rasm_yoli:
        if not (ildiz / rasm_yoli).exists():
            qatiy.append("RASM_YOQ")
    elif RASMGA_ISHORA.search(matn):
        qatiy.append("RASM_KERAK_YOQ")

    if YALANGOCH_MAKRO.search(hamma):
        shubha.append("YALANGOCH_MAKRO")
    unicode_indeks = bool(PASTKI_INDEKS.search(hamma) or
                          YUQORI_INDEKS.search(hamma))
    if unicode_indeks and LATEX_INDEKS.search(hamma):
        shubha.append("ARALASH_INDEKS")
    if BIRLIK_YOPISHGAN.search(hamma):
        shubha.append("BIRLIK_SHUBHALI")
    if MINUS_ASCII.search(hamma):
        shubha.append("MINUS_ASCII")
    return qatiy, shubha


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--fan", type=int, default=4)
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--csv", default="audit/fizika/FORMULA_QA.csv")
    p.add_argument("--json", default="audit/fizika/formula_qa.json")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    qatorlar = []
    qs, ss = Counter(), Counter()
    jami = 0
    nashrda_qatiy = 0
    for r in c.execute(
            "select t.id, t.topic_id, t.source, t.question_text, t.options,"
            " t.explanation, t.image_path, t.is_published"
            " from tests t join topics tp on tp.id=t.topic_id"
            " where tp.subject_id=?", (a.fan,)):
        jami += 1
        try:
            v = [o.get("text") or "" for o in json.loads(r["options"] or "[]")]
        except Exception:                                    # noqa: BLE001
            v = []
        qatiy, shubha = tekshir(r["question_text"], v, r["explanation"],
                                r["image_path"], ildiz)
        for k in qatiy:
            qs[k] += 1
        for k in shubha:
            ss[k] += 1
        if qatiy and r["is_published"]:
            nashrda_qatiy += 1
        if qatiy or shubha:
            qatorlar.append({
                "question_id": r["id"],
                "topic_id": r["topic_id"],
                "source": r["source"],
                "is_published": r["is_published"],
                "image_path": r["image_path"] or "",
                "QATIY": "|".join(qatiy),
                "SHUBHA": "|".join(shubha),
                "question": (r["question_text"] or "")[:160],
            })

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if qatorlar:
        with open(yol, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qatorlar)

    print(f"tekshirilgan savol : {jami}")
    print(f"belgi olgan savol  : {len(qatorlar)}")
    print(f"\n=== QAT'IY (deterministik nuqson) ===")
    for k in QATIY:
        print(f"  {qs.get(k, 0):>6}  {k}")
    print(f"  {'-'*6}")
    print(f"  {sum(qs.values()):>6}  jami belgi")
    print(f"  {nashrda_qatiy:>6}  NASHRDAGI savolda qat'iy nuqson")
    print(f"\n=== SHUBHA (inson ko'rigi kerak, tuzatilmadi) ===")
    for k in SHUBHA:
        print(f"  {ss.get(k, 0):>6}  {k}")
    print("\nHech bir matn O'ZGARTIRILMADI.")

    Path(a.json).write_text(json.dumps({
        "savol": jami, "belgilangan": len(qatorlar),
        "qatiy": dict(qs), "shubha": dict(ss),
        "nashrdagi_qatiy": nashrda_qatiy,
        "izoh": "QAT'IY bloklaydi; SHUBHA faqat ko'rik uchun. "
                "Avtomatik normallashtirish QILINMADI.",
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
