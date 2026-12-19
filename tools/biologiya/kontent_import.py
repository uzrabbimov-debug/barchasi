# -*- coding: utf-8 -*-
"""Dars bloklari, rasmlar va kartochkalarni bazaga kiritadi.

Manba (audit o'tgan kanonik papkalar):

    06_nazariya/bloklar*.json     → lesson_blocks
    06_nazariya/kartochka*.json   → flashcards
    07_rasmlar/rasmlar*.json      → learning_images

FORMAT

    bloklar*.json
      {"mahorat": "Gameta tuzish", "kind": "TEXT", "order": 1,
       "title": "Gameta nima?", "body": "...", "davomiylik": 90,
       "manba": "Biologiya 9-sinf, 88-bet"}

    kartochka*.json
      {"front": "Mitoxondriya vazifasi?", "back": "ATP sintezi",
       "mahorat": "Mitoxondriya tuzilishi", "difficulty": 2,
       "manba": "Biologiya 9-sinf, 42-bet"}

    rasmlar*.json
      {"path": "fanlar/biologiya/07_rasmlar/hujayra.png",
       "mahorat": "Hujayra tuzilishi", "caption": "Hujayra",
       "labels": ["yadro", "mitoxondriya"],
       "manba": "Biologiya 9-sinf, 31-bet", "huquq": "maktab darsligi"}

QAT'IY QOIDALAR

  · `manba` majburiy — manbasiz material RAD qilinadi.
  · Rasm faylining O'ZI diskda bo'lishi shart: yo'q faylga
    ishora qiluvchi yozuv keyin o'quvchi ekranida bo'sh joy
    bo'lib chiqadi va buni hech kim sezmaydi.
  · Rasmda `labels` bo'sh bo'lsa — ogohlantirish. AI rasmni
    «taxmin qilib» tahlil qilmaydi, ya'ni belgisiz rasm rasmli
    savolda ishlatilmaydi.
  · Yozuvlar sukut bo'yicha `is_published = 0` bilan kiradi:
    mutaxassis tasdiqlamaguncha o'quvchiga chiqmaydi.

    venv/Scripts/python.exe tools/biologiya/kontent_import.py         # quruq
    venv/Scripts/python.exe tools/biologiya/kontent_import.py --yoz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from bot.models_oquv import BLOK_TURLARI  # noqa: E402
from migrations._zaxira import BAZA, zaxira_ol  # noqa: E402

FAN = ILDIZ / "fanlar" / "biologiya"
FAN_KODI = "biology"


def _oqi(papka: Path, naqsh: str) -> list[dict]:
    if not papka.exists():
        return []
    qatorlar: list[dict] = []
    for f in sorted(papka.glob(naqsh)):
        data = json.loads(f.read_text(encoding="utf-8"))
        qatorlar += data if isinstance(data, list) else data.get("items", [])
    return qatorlar


def _mahoratlar(conn) -> dict[str, tuple[int, int, int]]:
    """{nom: (mahorat_id, topic_id, subtopic_id)}"""
    rows = conn.execute(
        "select mt.name, mt.id, mt.topic_id, mt.subtopic_id from method_types mt "
        "join topics t on t.id = mt.topic_id "
        "join subjects s on s.id = t.subject_id where s.code = ?",
        (FAN_KODI,)).fetchall()
    return {r[0]: (r[1], r[2], r[3]) for r in rows}


def _fan_id(conn) -> int:
    row = conn.execute("select id from subjects where code = ?", (FAN_KODI,)).fetchone()
    if row is None:
        raise SystemExit(f"Fan topilmadi: subjects.code = '{FAN_KODI}'")
    return row[0]


def kiritsh(conn, *, yoz: bool) -> tuple[dict[str, int], list[str]]:
    fan_id = _fan_id(conn)
    nomlar = _mahoratlar(conn)
    sanoq = {"blok": 0, "kartochka": 0, "rasm": 0}
    xatolar: list[str] = []

    def mahorat(q, i, nima):
        nom = (q.get("mahorat") or "").strip()
        if not nom:
            return None
        if nom not in nomlar:
            xatolar.append(f"{nima} {i}: mahorat topilmadi — «{nom}»")
            return False
        return nomlar[nom]

    # ── rasmlar (bloklardan OLDIN: blok rasmga ishora qilishi mumkin) ──
    rasm_id: dict[str, int] = {}
    for i, q in enumerate(_oqi(FAN / "07_rasmlar", "rasmlar*.json"), 1):
        yol = (q.get("path") or "").strip()
        manba = (q.get("manba") or "").strip()
        if not yol or not manba:
            xatolar.append(f"rasm {i}: «path» yoki «manba» bo'sh")
            continue
        if not (ILDIZ / yol).exists():
            xatolar.append(f"rasm {i}: fayl diskda yo'q — {yol}")
            continue
        if not q.get("labels"):
            xatolar.append(
                f"rasm {i}: «labels» bo'sh — rasmli savolda ishlatilmaydi ({yol})")

        m = mahorat(q, i, "rasm")
        if m is False:
            continue
        sid, tid, _ = m if m else (None, None, None)

        bor = conn.execute(
            "select id from learning_images where path = ?", (yol,)).fetchone()
        if bor:
            rasm_id[yol] = bor[0]
            continue
        cur = conn.execute(
            "insert into learning_images (subject_id, topic_id, skill_id, path, "
            "caption, labels, manba, huquq) values (?, ?, ?, ?, ?, ?, ?, ?)",
            (fan_id, tid, sid, yol, q.get("caption"),
             json.dumps(q.get("labels") or [], ensure_ascii=False),
             manba, q.get("huquq")))
        rasm_id[yol] = cur.lastrowid
        sanoq["rasm"] += 1

    # ── dars bloklari ──
    for i, q in enumerate(_oqi(FAN / "06_nazariya", "bloklar*.json"), 1):
        kind = (q.get("kind") or "").strip().upper()
        if kind not in BLOK_TURLARI:
            xatolar.append(
                f"blok {i}: noma'lum kind «{kind}» "
                f"(ruxsat etilgan: {', '.join(BLOK_TURLARI)})")
            continue
        if not (q.get("manba") or "").strip():
            xatolar.append(f"blok {i}: «manba» bo'sh")
            continue
        m = mahorat(q, i, "blok")
        if m is False:
            continue
        if not m:
            xatolar.append(f"blok {i}: «mahorat» bo'sh")
            continue
        sid, tid, stid = m

        bor = conn.execute(
            "select id from lesson_blocks where skill_id = ? and kind = ? "
            'and "order" = ?', (sid, kind, int(q.get("order") or 0))).fetchone()
        if bor:
            continue
        conn.execute(
            'insert into lesson_blocks (topic_id, subtopic_id, skill_id, kind, '
            '"order", title, body, image_id, davomiylik, manba, is_published) '
            "values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)",
            (tid, stid, sid, kind, int(q.get("order") or 0),
             q.get("title"), q.get("body"),
             rasm_id.get((q.get("image_path") or "").strip()),
             int(q.get("davomiylik") or 60), q["manba"]))
        sanoq["blok"] += 1

    # ── kartochkalar ──
    for i, q in enumerate(_oqi(FAN / "06_nazariya", "kartochka*.json"), 1):
        front, back = (q.get("front") or "").strip(), (q.get("back") or "").strip()
        manba = (q.get("manba") or "").strip()
        if not front or not back or not manba:
            xatolar.append(f"kartochka {i}: «front», «back» yoki «manba» bo'sh")
            continue
        m = mahorat(q, i, "kartochka")
        if m is False:
            continue
        sid, tid, stid = m if m else (None, None, None)

        bor = conn.execute(
            "select id from flashcards where subject_id = ? and front = ?",
            (fan_id, front)).fetchone()
        if bor:
            continue
        conn.execute(
            "insert into flashcards (subject_id, topic_id, subtopic_id, skill_id, "
            "front, back, difficulty, manba, is_published) "
            "values (?, ?, ?, ?, ?, ?, ?, ?, 0)",
            (fan_id, tid, stid, sid, front, back,
             int(q.get("difficulty") or 2), manba))
        sanoq["kartochka"] += 1

    return sanoq, xatolar


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    if a.yoz:
        print(f"Zaxira: {zaxira_ol(a.baza)}")

    conn = sqlite3.connect(a.baza)
    try:
        conn.execute("BEGIN")
        sanoq, xatolar = kiritsh(conn, yoz=a.yoz)

        # Faqat «labels bo'sh» ogohlantirish; qolgani to'xtatadi.
        jiddiy = [x for x in xatolar if "labels" not in x]
        if jiddiy:
            conn.rollback()
            print("IMPORT RAD QILINDI:")
            print("\n".join(f"  {x}" for x in jiddiy[:30]))
            return 2

        for x in xatolar:
            print(f"  ⚠️  {x}")

        if not a.yoz:
            conn.rollback()
            print("\nQURUQ YUGURISH — hech narsa yozilmadi")
        else:
            conn.commit()

        print(f"\nRasm      : {sanoq['rasm']}")
        print(f"Dars bloki: {sanoq['blok']}")
        print(f"Kartochka : {sanoq['kartochka']}")
        print("\nHammasi is_published = 0 — mutaxassis tasdiqlamaguncha "
              "o'quvchiga chiqmaydi.")
        if not a.yoz:
            print("Yozish uchun: --yoz")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
