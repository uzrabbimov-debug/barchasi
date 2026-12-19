# -*- coding: utf-8 -*-
"""Geografiya — Milliy sertifikat mavzu testlari (T1–T14) va ulardagi kalitli yopiq savollar, 06.10.2026.

Kim so'radi: egasi, 06.10.2026 («serverda botda geografiyani ishga tushir, nazariya testlar ham aniq
qilib xatolarsiz qo'sh»).
Kirish: `tools/geografiya_bot/testlar.py` natijasi — `data/geografiya_test/items.json` va brend kartalar
`data/geografiya_test/rasm/<topic_code>/<id>.jpg` (kalit — manbadagi; to'qilgan savol yo'q).

  * mavzular: `topics.code = geo_ms_t01 … geo_ms_t14`, bo'lim 141 «Milliy sertifikat: mavzu testlari»,
    tartib 3000+N (darslik qo'llanmasi — 1001..; `geografiya_premium_qollanma.py`); har mavzuga bitta
    qism + usul (biologiya/tarix sxemasi);
  * `image_path` = brend karta (bot o'z kartasini chizmaydi, shu rasmni yuboradi); karta fayli bo'lmasa
    savol YOZILMAYDI;
  * `source` = "geo:<hovuz id>" — takroriy ishga tushirish xavfsiz;
  * is_published=1, is_premium_only=0, review_status NULL (mutaxassis paneli navbatida ko'rinadi).

    python migrations/geografiya_test_yukla.py --baza data/ai_ustoz.db [--quruq]
    python migrations/geografiya_test_yukla.py --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
FAN_ID = 9
PREFIKS = "geo:"
KOD = "geo_ms_t"
BOLIM_NO, BOLIM = 141, "Milliy sertifikat: mavzu testlari"
TARTIB_BOSHI = 3000
OFFSET = 91000                      # subtopics.source_id (qo'llanma 90001..90434)


def _zaxira(baza: Path, vaqt: str) -> Path:
    yol = baza.with_name(f"{baza.name}.geo_test_{vaqt}.bak")
    s, z = sqlite3.connect(baza), sqlite3.connect(yol)
    with z:
        s.backup(z)
    z.close()
    s.close()
    return yol


def orqaga(db: sqlite3.Connection, quruq: bool) -> None:
    """Savollar: urinish bo'lsa yashiriladi, bo'lmasa o'chiriladi. Mavzular: bog'liq narsa qolmasa o'chiriladi."""
    urin = db.execute("select count(*) from test_attempts where test_id in (select id from tests where source like ?)",
                      (PREFIKS + "%",)).fetchone()[0]
    n = db.execute("select count(*) from tests where source like ?", (PREFIKS + "%",)).fetchone()[0]
    if urin:
        print(f"urinish bor ({urin}) — {n} savol o'chirilmaydi, yashiriladi; mavzular qoladi")
        if not quruq:
            with db:
                db.execute("update tests set is_published=0 where source like ?", (PREFIKS + "%",))
        return
    print("o'chiriladi:", n, "savol va", KOD + "NN mavzulari")
    if quruq:
        return
    with db:
        db.execute("delete from tests where source like ?", (PREFIKS + "%",))
        for (tid,) in db.execute("select id from topics where subject_id=? and code like ?", (FAN_ID, KOD + "%")).fetchall():
            if db.execute("select count(*) from tests where topic_id=?", (tid,)).fetchone()[0]:
                continue
            db.execute("delete from method_types where topic_id=?", (tid,))
            db.execute("delete from subtopics where topic_id=?", (tid,))
            db.execute("delete from topics where id=?", (tid,))


def mavzular(db: sqlite3.Connection, nomlar: dict[str, str], hozir: str, quruq: bool) -> dict[str, int]:
    kod_id = dict(db.execute("select code,id from topics where subject_id=? and code like ?", (FAN_ID, KOD + "%")))
    yangi = 0
    for t, nom in nomlar.items():
        n = int(t[1:])
        kod = f"{KOD}{n:02d}"
        if kod in kod_id:
            continue
        yangi += 1
        if quruq:
            continue
        tid = db.execute(
            """insert into topics (code, name_uz_lat, name_uz_cyr, description, icon, "order", target_goal,
                   subject_id, section_no, section) values (?,?,?,?,?,?,?,?,?,?)""",
            (kod, nom, nom, "Milliy sertifikat namunaviy testlari bo'yicha mavzu testi", "🌍",
             TARTIB_BOSHI + n, "both", FAN_ID, BOLIM_NO, BOLIM)).lastrowid
        sid = db.execute("""insert into subtopics (topic_id, name, "order", source_id, created_at)
                            values (?,?,1,?,?)""", (tid, nom, OFFSET + n, hozir)).lastrowid
        db.execute("""insert into method_types (subtopic_id, topic_id, section_no, name, "order", created_at,
                          name_locked, is_calculation, needs_image) values (?,?,?,?,1,?,1,0,0)""",
                   (sid, tid, BOLIM_NO, nom, hozir))
        kod_id[kod] = tid
    print(f"  mavzu yangi {yangi}, bor {len(nomlar) - yangi}")
    return kod_id


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baza", required=True)
    ap.add_argument("--items", default=str(ILDIZ / "data/geografiya_test/items.json"))
    ap.add_argument("--orqaga", action="store_true")
    ap.add_argument("--quruq", action="store_true", help="yozmasdan hisoblash")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    baza = Path(a.baza)
    db = sqlite3.connect(baza)
    fan = db.execute("select code from subjects where id=?", (FAN_ID,)).fetchone()
    if not fan or fan[0] != "geography":
        raise SystemExit(f"✗ subjects.id={FAN_ID} geography emas: {fan}")
    if a.orqaga:
        orqaga(db, a.quruq)
        return 0

    vaqt = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    hozir = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    if not a.quruq:
        print("zaxira:", _zaxira(baza, vaqt))
    d = json.loads(Path(a.items).read_text(encoding="utf-8"))
    with db:
        kod_id = mavzular(db, d["mavzular"], hozir, a.quruq)
        bor = {r[0] for r in db.execute("select source from tests where source like ?", (PREFIKS + "%",))}
        yoz, hisob = [], Counter()
        for it in d["items"]:
            if it["source"] in bor:
                hisob["o'tkazildi: allaqachon bor"] += 1
                continue
            if not (ILDIZ / it["image_path"]).is_file():
                hisob["o'tkazildi: karta yo'q"] += 1
                continue
            assert it["kalit"] in "ABCD" and [o["id"] for o in it["opts"]] == list("ABCD"), it["id"]
            tid = kod_id.get(it["topic_code"])
            if tid is None and not a.quruq:
                raise SystemExit(f"✗ mavzu yo'q: {it['topic_code']}")
            yoz.append((tid, it["savol"], json.dumps(it["opts"], ensure_ascii=False), it["kalit"], "", 0.0,
                        it["source"], 0, 1, 0, 0, 0, hozir, "mcq", it["image_path"], 0))
            hisob["yoziladi"] += 1
        for k, v in sorted(hisob.items()):
            print(f"  {k:32} {v}")
        if a.quruq:
            print("(quruq rejim — hech narsa yozilmadi)")
            db.rollback()
            return 0
        ustun = ["topic_id", "question_text", "options", "correct_option_id", "explanation", "difficulty", "source",
                 "is_premium_only", "is_published", "is_ai_generated", "total_attempts", "correct_attempts",
                 "created_at", "answer_kind", "image_path", "has_visual"]
        if "has_visual" not in {r[1] for r in db.execute("PRAGMA table_info(tests)")}:   # eski sxema (dev)
            ustun.pop()
            yoz = [q[:-1] for q in yoz]
        db.executemany(f"insert into tests ({', '.join(ustun)}) values ({', '.join('?' * len(ustun))})", yoz)
    print("yozildi:", len(yoz))
    return 0


if __name__ == "__main__":
    sys.exit(main())
