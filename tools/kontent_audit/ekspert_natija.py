# -*- coding: utf-8 -*-
"""EKSPERT NATIJASINI QABUL QILISH VA TAHLIL QILISH (13- va 14-band).

Bu skript TAHLIL qiladi, NASHR QILMAYDI. U bankdagi `tasdiq` ustuniga
ham tegmaydi: qaror egasiniki, skript faqat raqamni beradi.

Nima qiladi:

  1. qaytgan faylni tekshiradi — ruxsat etilgan qaror, buzilgan qator,
     yo'qolgan yoki qo'shilgan savol, o'zgartirilgan savol matni;
  2. qarorlarni KESIMLAR bo'yicha sanaydi: sinf, mavzu, manba,
     tuzilish turi, qiyinlik, ko'rik to'plami;
  3. muammo klasterlarini chiqaradi — `ISSUE_TYPE` qaysi guruhda
     to'planganini;
  4. APPROVE / FIX / REJECT / REVIEW_REQUIRED ro'yxatlarini yozadi.

14-band: bitta global foizni ko'r-ko'rona yoymaydi. Agar muammo
ma'lum bir manba yoki tuzilish turida to'plangan bo'lsa, skript
o'sha guruhning BUTUN populyatsiyasini ko'rsatadi — egasi qaysi
qismni tasdiqlashni o'zi hal qiladi.

SAVOL MATNI HECH QACHON JIM O'ZGARTIRILMAYDI: qaytgan faylda matn
boshqacha bo'lsa, u XATO sifatida yoziladi, qabul qilinmaydi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit import provenans as P  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

QARORLAR = ("APPROVE", "FIX", "REJECT", "REVIEW_REQUIRED")
HA_YOQ = {"HA", "YO'Q", "YOQ", "YES", "NO", "HA.", ""}

# Kesimlar — 12-band aynan shularni talab qiladi.
KESIMLAR = ("class", "topic_id", "source", "construction_type",
            "difficulty_level_5", "REVIEW_SET")


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").strip().lower()
    s = re.sub(r"[‘’ʻʼ'`´]", "'", s)
    return re.sub(r"\s+", " ", s)


def paketni_oqi(yol: Path) -> dict:
    """Asl paket — solishtirish uchun etalon."""
    asl = {}
    for q in csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"):
        asl[q["question_id"]] = q
    return asl


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--natija", required=True,
                   help="ekspert to'ldirgan CSV")
    p.add_argument("--paket", default="audit/tarix/EXPERT_REVIEW_PACKAGE.csv",
                   help="yuborilgan asl paket (etalon)")
    p.add_argument("--bank", default="data/rebuild/tarix_bank.db")
    p.add_argument("--chiqish", default="audit/tarix/ekspert_natija")
    a = p.parse_args(argv)

    asl = paketni_oqi(Path(a.paket))
    chiq = Path(a.chiqish)
    chiq.mkdir(parents=True, exist_ok=True)

    qatorlar, xatolar = [], []
    korilgan = set()
    for i, q in enumerate(csv.DictReader(
            io.open(a.natija, encoding="utf-8-sig"), delimiter=";"), start=2):
        qid = (q.get("question_id") or "").strip()
        if not qid:
            xatolar.append({"satr": i, "question_id": "",
                            "xato": "question_id bo'sh"})
            continue
        if qid not in asl:
            xatolar.append({"satr": i, "question_id": qid,
                            "xato": "bu savol yuborilgan paketda YO'Q"})
            continue
        if qid in korilgan:
            xatolar.append({"satr": i, "question_id": qid,
                            "xato": "savol ikki marta uchradi"})
            continue
        korilgan.add(qid)

        qaror = (q.get("DECISION") or "").strip().upper()
        if qaror not in QARORLAR:
            xatolar.append({"satr": i, "question_id": qid,
                            "xato": f"noma'lum DECISION: «{qaror}»"})
            continue

        # SAVOL MATNI VA KALIT O'ZGARMAGANINI TEKSHIRAMIZ.
        e = asl[qid]
        for ustun in ("question", "correct_answer", "A", "B", "C", "D"):
            if normalize(q.get(ustun, "")) != normalize(e.get(ustun, "")):
                xatolar.append({
                    "satr": i, "question_id": qid,
                    "xato": f"«{ustun}» ustuni o'zgartirilgan — qabul qilinmadi"})
                break
        else:
            birlashgan = dict(e)
            birlashgan.update({k: (q.get(k) or "").strip()
                               for k in q if k.isupper()})
            birlashgan["DECISION"] = qaror
            qatorlar.append(birlashgan)

    yoqolgan = sorted(set(asl) - korilgan)

    # ── Statistika ────────────────────────────────────────────────
    umumiy = Counter(q["DECISION"] for q in qatorlar)
    kesim = {k: defaultdict(Counter) for k in KESIMLAR}
    for q in qatorlar:
        for k in KESIMLAR:
            kesim[k][q.get(k) or "(yo'q)"][q["DECISION"]] += 1

    muammo = Counter(q.get("ISSUE_TYPE") or "(yozilmagan)"
                     for q in qatorlar if q["DECISION"] != "APPROVE")

    # ── Ro'yxatlar ────────────────────────────────────────────────
    for qaror in QARORLAR:
        royxat = [q for q in qatorlar if q["DECISION"] == qaror]
        if not royxat:
            continue
        with open(chiq / f"{qaror}.csv", "w", encoding="utf-8-sig",
                  newline="") as f:
            w = csv.DictWriter(
                f, delimiter=";", lineterminator="\n",
                fieldnames=["REVIEW_SET", "question_id", "class", "topic_id",
                            "topic_name", "source", "construction_type",
                            "difficulty_level_5", "intermediate_test_id",
                            "ISSUE_TYPE", "CORRECTION_NEEDED",
                            "EXPERT_COMMENT", "DECISION"],
                extrasaction="ignore")
            w.writeheader()
            w.writerows(royxat)

    if xatolar:
        with open(chiq / "XATOLAR.csv", "w", encoding="utf-8-sig",
                  newline="") as f:
            w = csv.DictWriter(f, fieldnames=["satr", "question_id", "xato"],
                               delimiter=";", lineterminator="\n")
            w.writeheader()
            w.writerows(xatolar)

    # ── Populyatsiya ta'siri (14-band) ────────────────────────────
    # Namuna faqat `UZZEHN_PRACTICE` populyatsiyasi haqida gapiradi.
    bank = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    bank.row_factory = sqlite3.Row
    populyatsiya = {r["manba_prefiksi"]: r["n"] for r in bank.execute(
        "select manba_prefiksi, count(*) n from savollar where tasnif=?"
        " group by 1", (P.UZZEHN_PRACTICE,))}

    # Namunadagi savolni manba guruhiga BANK orqali bog'laymiz. Paketdagi
    # `source` ustuni to'liq fayl yo'li, prefiks emas — yo'l bo'yicha
    # moslashtirish xato natija berardi.
    prefiks = {str(r["id"]): r["manba_prefiksi"] for r in bank.execute(
        "select id, manba_prefiksi from savollar")}

    mashq = [q for q in qatorlar if q["REVIEW_SET"] == "PRACTICE_SAMPLE"]
    tasir = []
    for manba, jami in sorted(populyatsiya.items()):
        namunada = [q for q in mashq
                    if prefiks.get(str(q["question_id"])) == manba]
        if not namunada:
            tasir.append({"source": manba, "population": jami,
                          "in_sample": 0, "note": "namunaga tushmagan"})
            continue
        s = Counter(q["DECISION"] for q in namunada)
        tasir.append({
            "source": manba, "population": jami, "in_sample": len(namunada),
            "APPROVE": s["APPROVE"], "FIX": s["FIX"],
            "REJECT": s["REJECT"], "REVIEW_REQUIRED": s["REVIEW_REQUIRED"],
            "approve_rate_pct": round(100.0 * s["APPROVE"] / len(namunada), 1),
            "note": "",
        })
    if tasir:
        with open(chiq / "POPULATION_IMPACT.csv", "w", encoding="utf-8-sig",
                  newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(
                max(tasir, key=len)), delimiter=";", lineterminator="\n",
                extrasaction="ignore")
            w.writeheader()
            w.writerows(tasir)

    xulosa = {
        "qabul_qilingan_qator": len(qatorlar),
        "xato_qator": len(xatolar),
        "javobsiz_qolgan": len(yoqolgan),
        "qarorlar": dict(umumiy),
        "kesimlar": {k: {kk: dict(vv) for kk, vv in v.items()}
                     for k, v in kesim.items()},
        "muammo_klasterlari": dict(muammo),
        "populyatsiya_tasiri": tasir,
        "NASHR_QILINDIMI": False,
        "izoh": "Bu tahlil. Bank o'zgartirilmadi, hech narsa nashr qilinmadi.",
    }
    (chiq / "xulosa.json").write_text(
        json.dumps(xulosa, ensure_ascii=False, indent=1), encoding="utf-8")

    # ── Ekran ─────────────────────────────────────────────────────
    print(f"qabul qilindi   : {len(qatorlar)}")
    print(f"XATO qator      : {len(xatolar)}")
    print(f"javobsiz qolgan : {len(yoqolgan)}")
    if xatolar:
        print("\n-- birinchi xatolar --")
        for x in xatolar[:8]:
            print(f"  {x['satr']:>5}  {x['question_id']:<16} {x['xato']}")
    print("\n=== QARORLAR ===")
    for k in QARORLAR:
        n = umumiy.get(k, 0)
        foiz = (100.0 * n / len(qatorlar)) if qatorlar else 0
        print(f"  {n:>4}  {k:<16} {foiz:5.1f}%")
    print("\n=== KO'RIK TO'PLAMI BO'YICHA ===")
    for k, v in kesim["REVIEW_SET"].items():
        print(f"  {k}: " + ", ".join(f"{d}={v[d]}" for d in QARORLAR if v[d]))
    if muammo:
        print("\n=== MUAMMO KLASTERLARI ===")
        for k, v in muammo.most_common(10):
            print(f"  {v:>4}  {k}")
    print("\n=== POPULYATSIYA TA'SIRI ===")
    for t in tasir:
        if t.get("in_sample"):
            print(f"  {t['source']:<22} populyatsiya {t['population']:>5}"
                  f" · namunada {t['in_sample']:>3}"
                  f" · APPROVE {t['approve_rate_pct']:>5.1f}%")
    print("\nNASHR QILINMADI. Bu faqat tahlil.")
    print(f"-> {chiq}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
