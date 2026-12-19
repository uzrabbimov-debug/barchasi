# -*- coding: utf-8 -*-
"""Ikkita varianti MATEMATIK jihatdan TENG bo'lgan savollarni topadi.

NEGA: 2026-08-19 dagi ekran yozuvida foydalanuvchi ikkita shunday savolni
belgiladi:

    «2,0496 ni mingdan bir xonagacha yaxlitlang»
        A) 2,050   ...   C) 2,05        <- ayni bir son
    «Yig'indini hisoblang» (javob 9)
        B) 10      ...   D) sqrt(100)   <- ayni bir son

Bunday savolning IKKITA to'g'ri javobi bor, ya'ni test sifatida yaroqsiz.
Nuqson na render xatosi beradi, na darvozalarga tushadi — variantlar
bo'sh emas, matn toza, javob kaliti mavjud. Uni faqat qiymatni HISOBLAB
solishtirish ushlaydi.

    python tools/qbank/variant_teng.py                 # butun bank
    python tools/qbank/variant_teng.py --fan 1         # faqat matematika
    python tools/qbank/variant_teng.py --toliq         # qiymatlari bilan

Vosita HECH NARSANI O'ZGARTIRMAYDI — faqat ro'yxat beradi. Javobni
tanlash yoki variantni almashtirish odam qarori.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = Path(__file__).resolve().parents[2] / "data" / "ai_ustoz.db"

# LaTeX bezaklari — qiymatga ta'sir qilmaydi.
TASHLA = re.compile(
    r"\$|\\displaystyle|\\left|\\right|\\,|\\;|\\!|\\ |\{|\}|~")
KASR = re.compile(r"\\[dt]?frac\s*(-?[\d.,]+|\w)\s*(-?[\d.,]+|\w)")
ILDIZ = re.compile(r"\\sqrt\s*(-?[\d.,]+)")
ARALASH = re.compile(r"^(-?\d+)\s+(\d+)/(\d+)$")     # 4 1/10
ODDIY = re.compile(r"^(-?\d+)\s*/\s*(-?\d+)$")


def _son(s: str):
    """Variant matnini songa aylantiradi; imkonsiz bo'lsa `None`."""
    if s is None:
        return None
    t = str(s).strip()
    if not t:
        return None
    # `\frac{a}{b}` -> `a/b`, `\sqrt{n}` -> hisoblab yuboramiz
    t = KASR.sub(r"\1/\2", t)
    t = TASHLA.sub("", t)
    t = ILDIZ.sub(lambda m: repr(math.sqrt(float(m.group(1).replace(",", ".")))), t)
    t = t.replace("\\cdot", "*").replace("\\times", "*")
    t = t.strip()
    # O'zbekcha o'nli vergul
    if re.fullmatch(r"-?\d+,\d+", t):
        t = t.replace(",", ".")
    m = ARALASH.match(t)
    if m:
        butun, sur, max = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if max == 0:
            return None
        ishora = -1 if butun < 0 else 1
        return float(abs(butun) + Fraction(sur, max)) * ishora
    m = ODDIY.match(t)
    if m:
        try:
            return float(Fraction(int(m.group(1)), int(m.group(2))))
        except ZeroDivisionError:
            return None
    try:
        return float(t)
    except ValueError:
        return None


def teng_juftlar(variantlar: dict) -> list[tuple[str, str, float]]:
    """Qiymati teng variant juftliklari."""
    sonlar = {}
    for k, v in variantlar.items():
        q = _son(v)
        if q is not None and math.isfinite(q):
            sonlar[k] = q
    juft = []
    kalitlar = sorted(sonlar)
    for i, a in enumerate(kalitlar):
        for b in kalitlar[i + 1:]:
            x, y = sonlar[a], sonlar[b]
            # Sof NISBIY chegara: `2,050` va `2,05` bir xil; `0,1` va
            # `0,11` emas. Ilgari bu yerda 1.0 lik pol turardi va u
            # `8e-9` bilan `9e-9` ni tenglashtirib yuborgan (id 22225).
            chek = max(abs(x), abs(y)) * 1e-9
            if abs(x - y) <= chek:
                juft.append((a, b, x))
    return juft


def ogirlik(juft: list, javob: str | None) -> str:
    """`halokatli` yoki `kosmetik`.

    Javob kaliti teng juftlikning ichida bo'lsa — savolning ikkita
    to'g'ri javobi bor, u yaroqsiz. Aks holda takrorlangan ikkala
    variant ham noto'g'ri: savol yechiladi, faqat tanlov toraygan.
    """
    k = (javob or "").strip()
    if k and any(k in (a, b) for a, b, _ in juft):
        return "halokatli"
    return "kosmetik"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fan", type=int, default=None, help="subject_id")
    p.add_argument("--toliq", action="store_true")
    p.add_argument("--halokatli", action="store_true",
                   help="faqat javobning o'zi takrorlanganlari")
    a = p.parse_args()

    con = sqlite3.connect(BAZA)
    con.row_factory = sqlite3.Row
    shart = "WHERE options_json IS NOT NULL AND options_json <> ''"
    if a.fan:
        shart += " AND subject_id = %d" % a.fan

    topildi = []
    korilgan = 0
    for r in con.execute(
        "SELECT id, subject_id, status, answer_key, options_json, stem_text"
        " FROM question_bank_v2 " + shart
    ):
        try:
            o = json.loads(r["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(o, dict) or len(o) < 2:
            continue
        korilgan += 1
        juft = teng_juftlar(o)
        if juft:
            topildi.append((r, o, juft))

    if a.halokatli:
        topildi = [t for t in topildi
                   if ogirlik(t[2], t[0]["answer_key"]) == "halokatli"]

    print("ko'rilgan savol      :", korilgan)
    print("teng variantli savol :", len(topildi))
    hal = sum(1 for t in topildi
              if ogirlik(t[2], t[0]["answer_key"]) == "halokatli")
    print("  halokatli          : %d  (javobning o'zi takrorlangan)" % hal)
    print("  kosmetik           : %d  (ikkala takror ham noto'g'ri)"
          % (len(topildi) - hal))
    if not topildi:
        print("\nTeng variantli savol topilmadi.")
        return 0

    fan = {}
    for r, _, _ in topildi:
        fan[r["subject_id"]] = fan.get(r["subject_id"], 0) + 1
    print("fan bo'yicha         :", fan)
    print()
    for r, o, juft in topildi[:60]:
        pora = "; ".join("%s=%r va %s=%r  (=%g)"
                         % (x, o[x], y, o[y], q) for x, y, q in juft)
        print("[%s] fan=%s %s javob=%s  %s"
              % (r["id"], r["subject_id"], r["status"], r["answer_key"],
                 ogirlik(juft, r["answer_key"]).upper()))
        print("    teng: %s" % pora)
        if a.toliq:
            print("    matn: %s" % (r["stem_text"] or "")[:96].replace("\n", " "))
            print("    var : %s" % r["options_json"][:130])
    if len(topildi) > 60:
        print("... yana %d ta" % (len(topildi) - 60))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
