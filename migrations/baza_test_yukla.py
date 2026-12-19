# -*- coding: utf-8 -*-
"""«Baza» Telegram papkasidan kalitli yopiq savollar — umumiy yuklovchi (har fan alohida chaqiriladi).

Kim so'radi: egasi, 12.10.2026 (brif v3 «BAZA TESTLARI → UZZEHN BOT»). Haqiqiy yuklash — egasining alohida «ha»si
bilan; avval `--quruq`.
Kirish: `data/baza/<fan>/items.json` (tools/baza quvuri) va har savolga karta `data/baza/<fan>/rasm/<topic>/<id>.jpg`.
Faqat holat=OK: manba kaliti mustaqil yechim bilan mos, botda ≥90% takrori yo'q. To'qilgan savol/kalit yo'q.

  * mavzular YARATILMAYDI — `topic_code` bazada bo'lmasa yozuv to'xtaydi (quruqda sanab ko'rsatiladi);
  * `source` = "baza:<fan>:<id>"; takroriy ishga tushirish xavfsiz (borlari o'tkaziladi);
  * har savolda karta: image_path + has_visual=1; answer_kind='mcq', is_published=1, is_premium_only=0;
  * yozishdan oldin bazaning to'liq zaxirasi (sqlite backup API).

    python migrations/baza_<fan>_test_yukla.py --baza data/ai_ustoz.db --quruq
    python migrations/baza_<fan>_test_yukla.py --baza data/ai_ustoz.db
    python migrations/baza_<fan>_test_yukla.py --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

FANLAR = {"tarix": (5, "history"), "biologiya": (7, "biology"), "geografiya": (9, "geography"), "fizika": (4, "physics")}


def _zaxira(baza: Path, fan: str, vaqt: str) -> Path:
    yol = baza.with_name(f"{baza.name}.baza_{fan}_{vaqt}.bak")
    s, z = sqlite3.connect(baza), sqlite3.connect(yol)
    with z:
        s.backup(z)
    z.close()
    s.close()
    return yol


def orqaga(db: sqlite3.Connection, prefiks: str, quruq: bool) -> None:
    """Urinish bo'lsa — yashiriladi (is_published=0), bo'lmasa o'chiriladi. Mavzularga tegilmaydi."""
    n = db.execute("select count(*) from tests where source like ?", (prefiks + "%",)).fetchone()[0]
    urin = db.execute("select count(*) from test_attempts where test_id in (select id from tests where source like ?)",
                      (prefiks + "%",)).fetchone()[0]
    if urin:
        print(f"urinish bor ({urin}) — {n} savol o'chirilmaydi, yashiriladi")
        if not quruq:
            with db:
                db.execute("update tests set is_published=0 where source like ?", (prefiks + "%",))
        return
    print("o'chiriladi:", n, "savol")
    if not quruq:
        with db:
            db.execute("delete from tests where source like ?", (prefiks + "%",))


def main(fan: str, argv: list[str] | None = None) -> int:
    fan_id, fan_kod = FANLAR[fan]
    prefiks = f"baza:{fan}:"
    ildiz = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser()
    ap.add_argument("--baza", required=True)
    ap.add_argument("--items", default=str(ildiz / f"data/baza/{fan}/items.json"))
    ap.add_argument("--orqaga", action="store_true")
    ap.add_argument("--quruq", action="store_true", help="yozmasdan hisoblash")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    baza = Path(a.baza)
    db = sqlite3.connect(baza)
    bor_fan = db.execute("select code from subjects where id=?", (fan_id,)).fetchone()
    if not bor_fan or bor_fan[0] != fan_kod:
        raise SystemExit(f"✗ subjects.id={fan_id} {fan_kod} emas: {bor_fan}")
    if a.orqaga:
        orqaga(db, prefiks, a.quruq)
        return 0

    vaqt = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    hozir = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    d = json.loads(Path(a.items).read_text(encoding="utf-8"))
    assert d.get("fan") == fan, f"items.json fani {d.get('fan')} ≠ {fan}"
    ildiz = Path(a.items).resolve().parents[3]   # <ildiz>/data/baza/<fan>/items.json — kartalar shu ildizga nisbiy
    kod_id = dict(db.execute("select code,id from topics where subject_id=?", (fan_id,)))
    bor = {r[0] for r in db.execute("select source from tests where source like ?", (prefiks + "%",))}
    yoz, hisob, mavzu_soni, yoq_mavzu = [], Counter(), Counter(), Counter()
    for it in d["items"]:
        assert it["source"] == prefiks + it["id"], it["id"]
        assert it["kalit"] in ("A", "B", "C", "D") and [o["id"] for o in it["opts"]] == list("ABCD"), it["id"]
        assert all(o["text"].strip() for o in it["opts"]) and it["savol"].strip(), it["id"]
        if it["source"] in bor:
            hisob["o'tkazildi: allaqachon bor"] += 1
            continue
        if not it["image_path"] or not (ildiz / it["image_path"]).is_file():
            hisob["o'tkazildi: karta fayli yo'q"] += 1
            continue
        tid = kod_id.get(it["topic_code"])
        if tid is None:
            yoq_mavzu[it["topic_code"]] += 1
            hisob["o'tkazildi: mavzu bazada yo'q"] += 1
            continue
        yoz.append((tid, it["savol"], json.dumps(it["opts"], ensure_ascii=False), it["kalit"], it["explanation"],
                    float(it["difficulty"]), it["source"], 0, 1, 0, 0, 0, hozir, "mcq", it["image_path"], 1))
        mavzu_soni[it["topic_code"]] += 1
        hisob["yoziladi"] += 1
    for k, v in sorted(hisob.items()):
        print(f"  {k:34} {v}")
    print("  mavzu bo'yicha:", dict(sorted(mavzu_soni.items())))
    if yoq_mavzu:
        print("  ✗ bazada yo'q mavzular:", dict(yoq_mavzu))
    if a.quruq:
        print("(quruq rejim — hech narsa yozilmadi)")
        return 0
    if yoq_mavzu:
        raise SystemExit("✗ mavzusi yo'q savollar bor — yozilmadi")
    if not yoz:
        print("yozildi: 0")
        return 0
    print("zaxira:", _zaxira(baza, fan, vaqt))
    ustun = ["topic_id", "question_text", "options", "correct_option_id", "explanation", "difficulty", "source",
             "is_premium_only", "is_published", "is_ai_generated", "total_attempts", "correct_attempts",
             "created_at", "answer_kind", "image_path", "has_visual"]
    if "has_visual" not in {r[1] for r in db.execute("PRAGMA table_info(tests)")}:   # eski sxema (dev)
        ustun.pop()
        yoz = [q[:-1] for q in yoz]
    with db:
        db.executemany(f"insert into tests ({', '.join(ustun)}) values ({', '.join('?' * len(ustun))})", yoz)
    print("yozildi:", len(yoz))
    return 0
