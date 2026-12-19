# -*- coding: utf-8 -*-
"""O'quv bazasini serverga import qilish (SERVERDA ishga tushiriladi).

`migrations/baza_export.json.gz` dan o'qiydi (uni lokalda
`tools/qbank/baza_eksport.py` yasaydi).

NEGA KERAK. 03.09.2026 o'lchovi: serverda 630 ta matematika savoli
bor edi, lokalda esa 30 717 ta; fizika va tarix serverda umuman
yo'q. Savollarni ko'chiradigan quvur mavjud emasdi — eski
`import_bank` boshqa jadval (`question_bank`) bilan ishlaydi.

XAVFSIZLIK QOIDALARI:

  • HECH NARSA O'CHIRILMAYDI. Faqat qo'shiladi yoki yangilanadi.
  • `id` ishlatilmaydi — server va lokalning raqamlari boshqa.
    Bog'lanish barqaror kalitlar bo'yicha (pastga qarang).
  • Savol matni mavjud bo'lsa QAYTA YOZILMAYDI: serverda qo'lda
    tuzatilgan savol import bilan orqaga qaytmasin. Faqat yo'q
    savollar qo'shiladi.
  • O'quvchilar ma'lumoti (`users`, `test_attempts`, natijalar)
    umuman tegilmaydi.

KALITLAR:

    fan     code
    mavzu   code
    qism    (mavzu_kodi, source_id)
    usul    (mavzu_kodi, qism_source_id, nom)
    savol   (mavzu_kodi, savol_matni)

Ishlatish:
    python -m migrations.baza_import            # quruq yurish
    python -m migrations.baza_import --apply
"""
from __future__ import annotations

import argparse
import gzip
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
MANBA = ILDIZ / "migrations" / "baza_export.json.gz"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def _baza_yoli() -> Path:
    """`.env` dagi DATABASE_URL dan fayl yo'lini oladi."""
    try:
        from bot.config import settings

        return Path(settings.DATABASE_URL.split("///")[-1])
    except Exception:
        return ILDIZ / "data" / "ai_ustoz.db"


def _ustunlar(c: sqlite3.Connection, jadval: str) -> set[str]:
    """Jadvalda AMALDA mavjud ustunlar."""
    return {r[1] for r in c.execute(f"PRAGMA table_info({jadval})")}


def _qosh(c: sqlite3.Connection, jadval: str, qiymatlar: dict,
          mavjud: set[str], yoz: bool):
    """Faqat MAVJUD ustunlarga yozadi.

    Nega kerak. Serverdagi jadval lokalnikidan eski bo'lishi mumkin:
    03.09.2026 da import `method_types has no column named
    cognitive_level` bilan yiqildi va bitta ham savol ko'chmadi.
    Ustun ro'yxatini qat'iy yozish o'rniga, har safar bazadan
    so'raladi — shunda import qaysi versiyada bo'lsa ham ishlaydi,
    yangi ustunlar esa bor joyda to'ldiriladi.

    Qaytaradi: yangi qatorning `id` si (yozilmasa `None`).
    """
    tanlangan = {k: v for k, v in qiymatlar.items() if k in mavjud}
    if not yoz:
        return None
    ustun = ", ".join(f'"{k}"' for k in tanlangan)
    joy = ", ".join("?" * len(tanlangan))
    cur = c.execute(f"INSERT INTO {jadval} ({ustun}) VALUES ({joy})",
                    tuple(tanlangan.values()))
    return cur.lastrowid


def bajar(yoz: bool = False, baza: Path | None = None) -> dict:
    yol = Path(baza) if baza else _baza_yoli()
    if not MANBA.exists():
        return {"xato": f"{MANBA.name} topilmadi — paketda bo'lishi kerak"}

    with gzip.open(MANBA, "rt", encoding="utf-8") as f:
        paket = json.load(f)

    c = sqlite3.connect(yol)
    c.row_factory = sqlite3.Row
    # `created_at` ustunlari NOT NULL va baza darajasida standart
    # qiymatga EGA EMAS: uni SQLAlchemy Python tomonda to'ldiradi.
    # To'g'ridan SQL bilan yozganda uni o'zimiz berishimiz shart —
    # aks holda import birinchi qatordayoq yiqiladi.
    hozir = datetime.utcnow().isoformat(sep=" ", timespec="seconds")

    # Serverdagi jadvallar lokalnikidan eski bo'lishi mumkin — qaysi
    # ustun bor bo'lsa, faqat o'shanga yoziladi.
    ust = {j: _ustunlar(c, j) for j in
           ("subjects", "topics", "subtopics", "method_types", "tests")}
    hisob = {"fan": 0, "mavzu": 0, "qism": 0, "usul": 0, "savol": 0,
             "otkazildi": 0}

    # Quruq yurishda ham HAQIQIY raqam chiqishi kerak.
    #
    # Ilgari quruq yurish yozmagani uchun yangi fanning `id` si
    # bo'lmasdi va uning mavzulari «o'tkazildi» deb sanalardi —
    # natijada «0 savol qo'shiladi» degan YOLG'ON hisobot chiqardi
    # (aslida 29 940 ta). Quruq yurish aynan shuni ko'rish uchun,
    # shuning uchun yozilmaganda soxta `id` beriladi.
    soxta = [-1]

    def soxta_id():
        soxta[0] -= 1
        return soxta[0]
    try:
        # ── 1. Fanlar ───────────────────────────────────────────
        fan_id = {r["code"]: r["id"] for r in c.execute(
            "SELECT id, code FROM subjects")}
        for f in paket["fanlar"]:
            if f["code"] in fan_id:
                continue
            yangi = _qosh(c, "subjects", {
                "code": f["code"], "name_uz_lat": f["name_uz_lat"],
                "name_uz_cyr": f["name_uz_cyr"], "icon": f["icon"],
                "description": f["description"], "order": f["order"],
                "is_active": f["is_active"], "created_at": hozir,
            }, ust["subjects"], yoz)
            fan_id[f["code"]] = yangi if yangi is not None else soxta_id()
            hisob["fan"] += 1

        # ── 2. Mavzular ─────────────────────────────────────────
        mavzu_id = {r["code"]: r["id"] for r in c.execute(
            "SELECT id, code FROM topics")}
        # Fizika INOVA taksonomiyasiga o'tgan bo'lsa (`fzi_*` bor), eski
        # `fz0*` mavzular ATAYLAB `section_no=0` — arxiv
        # (`migrations/fizika_inova_taksonomiya.py`). Pastdagi «bo'lim
        # raqamini to'ldirish» ularni bo'sh deb qayta ochib yuborardi:
        # 13.09.2026 mashqida 22 ta arxiv mavzu shu yo'l bilan faol bo'ldi,
        # eksportda esa ular hali `section_no>0`.
        inova_fizika = any(k.startswith("fzi_") for k in mavzu_id)
        for t in paket["mavzular"]:
            sid = fan_id.get(t["fan_kodi"])
            if sid is None:
                hisob["otkazildi"] += 1
                continue
            if t["code"] in mavzu_id:
                # Mavjud mavzuda bo'lim raqami yo'q bo'lsa to'ldiramiz:
                # video paneli aynan shu raqam bo'yicha guruhlaydi va
                # nol bo'lsa ro'yxat bo'sh chiqadi.
                arxiv = inova_fizika and t["code"].startswith("fz0")
                if yoz and t["section_no"] and not arxiv:
                    c.execute(
                        "UPDATE topics SET section_no=?, section=? "
                        "WHERE id=? AND (section_no IS NULL OR section_no=0)",
                        (t["section_no"], t["section"], mavzu_id[t["code"]]))
                continue
            yangi = _qosh(c, "topics", {
                "code": t["code"], "name_uz_lat": t["name_uz_lat"],
                "name_uz_cyr": t["name_uz_cyr"], "description": t["description"],
                "icon": t["icon"], "order": t["order"],
                "target_goal": t["target_goal"], "subject_id": sid,
                "section_no": t["section_no"], "section": t["section"],
            }, ust["topics"], yoz)
            mavzu_id[t["code"]] = yangi if yangi is not None else soxta_id()
            hisob["mavzu"] += 1

        # ── 3. Qism-mavzular ────────────────────────────────────
        qism_id = {}
        for r in c.execute(
            "SELECT sub.id, t.code AS mk, sub.source_id FROM subtopics sub "
            "JOIN topics t ON t.id = sub.topic_id"
        ):
            qism_id[(r["mk"], r["source_id"])] = r["id"]
        for s in paket["qismlar"]:
            kalit = (s["mavzu_kodi"], s["source_id"])
            tid = mavzu_id.get(s["mavzu_kodi"])
            if tid is None or kalit in qism_id:
                continue
            yangi = _qosh(c, "subtopics", {
                "topic_id": tid, "name": s["name"], "order": s["order"],
                "source_id": s["source_id"], "description": s["description"],
                "created_at": hozir,
            }, ust["subtopics"], yoz)
            qism_id[kalit] = yangi if yangi is not None else soxta_id()
            hisob["qism"] += 1

        # ── 4. Usul turlari ─────────────────────────────────────
        usul_id = {}
        for r in c.execute(
            "SELECT m.id, t.code AS mk, sub.source_id AS qs, m.name "
            "FROM method_types m JOIN topics t ON t.id = m.topic_id "
            "LEFT JOIN subtopics sub ON sub.id = m.subtopic_id"
        ):
            usul_id[(r["mk"], r["qs"], r["name"])] = r["id"]
        for m in paket["usullar"]:
            kalit = (m["mavzu_kodi"], m["qism_src"], m["name"])
            tid = mavzu_id.get(m["mavzu_kodi"])
            sub = qism_id.get((m["mavzu_kodi"], m["qism_src"]))
            if tid is None or kalit in usul_id:
                continue
            yangi = _qosh(c, "method_types", {
                "subtopic_id": sub, "topic_id": tid,
                "section_no": m["section_no"], "name": m["name"],
                "canonical_template": m["canonical_template"],
                "sample_solved": m["sample_solved"],
                "difficulty": m["difficulty"], "frequency": m["frequency"],
                "order": m["order"], "source_id": m["source_id"],
                "cognitive_level": m["cognitive_level"],
                "test_kind": m["test_kind"],
                "ball_official": m["ball_official"], "created_at": hozir,
            }, ust["method_types"], yoz)
            usul_id[kalit] = yangi if yangi is not None else soxta_id()
            hisob["usul"] += 1

        # ── 5. Savollar ─────────────────────────────────────────
        bor = set()
        for r in c.execute(
            "SELECT t.code AS mk, te.question_text FROM tests te "
            "JOIN topics t ON t.id = te.topic_id"
        ):
            bor.add((r["mk"], r["question_text"]))

        for q in paket["savollar"]:
            kalit = (q["mavzu_kodi"], q["question_text"])
            tid = mavzu_id.get(q["mavzu_kodi"])
            if tid is None or kalit in bor:
                continue
            bor.add(kalit)
            mid = usul_id.get(
                (q["mavzu_kodi"], q["qism_src"], q["usul_nomi"]))
            _qosh(c, "tests", {
                "topic_id": tid, "question_text": q["question_text"],
                "options": q["options"],
                "correct_option_id": q["correct_option_id"],
                "explanation": q["explanation"], "difficulty": q["difficulty"],
                "source": q["source"], "is_premium_only": q["is_premium_only"],
                "is_published": 1, "is_ai_generated": 0,
                "total_attempts": 0, "correct_attempts": 0,
                "method_type_id": mid, "created_at": hozir,
                # Ochiq savolda javob matni `open_answer` da. Eski
                # paketda bu maydonlar yo'q — `get` bilan olinadi.
                "answer_kind": q.get("answer_kind") or "mcq",
                "open_answer": q.get("open_answer"),
            }, ust["tests"], yoz)
            hisob["savol"] += 1

        if yoz:
            c.commit()

        hisob["nashrda"] = c.execute(
            "SELECT count(*) FROM tests WHERE is_published=1").fetchone()[0]
        return hisob
    finally:
        c.close()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--baza", default=None)
    a = p.parse_args()

    n = bajar(yoz=a.apply, baza=a.baza)
    if "xato" in n:
        print("XATO:", n["xato"])
        return 1

    print("Yozildi" if a.apply else "Quruq yurish (yozilmadi)")
    print(f"  yangi fan     : {n['fan']}")
    print(f"  yangi mavzu   : {n['mavzu']}")
    print(f"  yangi qism    : {n['qism']}")
    print(f"  yangi usul    : {n['usul']}")
    print(f"  yangi savol   : {n['savol']}")
    if n["otkazildi"]:
        print(f"  o'tkazildi    : {n['otkazildi']} (fani topilmadi)")
    print(f"  nashrda jami  : {n['nashrda']}")
    if not a.apply:
        print("\nYozish uchun: --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
