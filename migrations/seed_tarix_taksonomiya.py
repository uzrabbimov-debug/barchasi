# -*- coding: utf-8 -*-
"""Tarix taksonomiyasi — RASMIY hujjatdan `topics` / `subtopics` / `method_types`.

Manba: `Tarix_Milliy_Sertifikat_RASMIY_mavzular_savol_turlari.xlsx`
        ("TARIX FANIDAN MILLIY TEST TIZIMI" rasmiy hujjati asosida)

Tuzilma matematika va fizika bilan BIR XIL:
    bo'lim (section_no) -> topics -> subtopics -> method_types

Hajm: 3 bo'lim, 51 mavzu, 426 qism mavzu, 4938 usul.

Nega alohida ustunlar qo'shiladi. Rasmiy hujjat har usul uchun uchta
qiymat beradi — kognitiv daraja (quyi/yuqori), test turi (Y-1/Y-2/O) va
ball (1.3/2.2/3.2). Ularni mavjud `difficulty`/`frequency` ustunlariga
tiqishtirish ma'lumotni yo'qotardi: `difficulty` matematikada "Oson (1/5)"
shaklida va uni ekspert paneli o'qiydi. Shuning uchun uchta YANGI, NULL
bo'lishi mumkin bo'lgan ustun qo'shiladi — matematika va fizika qatorlari
ularda NULL qoladi va ularning xatti-harakati o'zgarmaydi.

`exam_slots` — rasmiy 45 topshiriqning o'rin xaritasi. "Ishonchli yadro"
maqsadi aynan shu jadval bo'yicha o'lchanadi: har o'rin uchun yetarli
savol bormi.

Ishlatish:
    python migrations/seed_tarix_taksonomiya.py           # ko'rsatadi
    python migrations/seed_tarix_taksonomiya.py --yoz     # yozadi

Qayta ishga tushirish xavfsiz: mavjud qatorlar kod bo'yicha topiladi va
dublikat yaratilmaydi.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MANBA = ILDIZ / "Tarix_Milliy_Sertifikat_RASMIY_mavzular_savol_turlari.xlsx"

FAN_ID = 5          # subjects.code = 'history'
IKONKA = "\U0001F4DC"
MAQSAD = "sertifikat"

# Bo'lim nomi -> raqam. Rasmiy hujjat tartibi.
BOLIMLAR = {
    "1. Siyosiy tarix": 1,
    "2. Ijtimoiy-iqtisodiy tarix": 2,
    "3. Mamlakatlar madaniyati": 3,
}

# Ball -> `difficulty` (matematika/fizika bilan bir xil shakl). Rasmiy
# hujjatda kognitiv daraja faqat ikki qiymatli (quyi/yuqori), ball esa
# uch pog'onali — shuning uchun daraja ballga qarab beriladi.
BALL_DARAJA = {"1.3": "Oson (2/5)", "2.2": "O'rta (3/5)", "3.2": "Qiyin (4/5)"}


def ustun_qosh(db: sqlite3.Connection, jadval: str, ustun: str, tur: str) -> bool:
    bor = {r[1] for r in db.execute("PRAGMA table_info(%s)" % jadval)}
    if ustun in bor:
        return False
    db.execute("ALTER TABLE %s ADD COLUMN %s %s" % (jadval, ustun, tur))
    return True


def sxema(db: sqlite3.Connection) -> list[str]:
    """Yangi ustunlar va `exam_slots` jadvali. Mavjud bo'lsa tegilmaydi."""
    ozgarish = []
    for ustun, tur in (("cognitive_level", "VARCHAR(16)"),
                       ("test_kind", "VARCHAR(8)"),
                       ("ball_official", "VARCHAR(8)")):
        if ustun_qosh(db, "method_types", ustun, tur):
            ozgarish.append("method_types." + ustun)

    db.execute("""
        CREATE TABLE IF NOT EXISTS exam_slots (
            subject_id      INTEGER NOT NULL REFERENCES subjects(id),
            slot_no         INTEGER NOT NULL,
            section         VARCHAR(64),
            test_kind       VARCHAR(8),
            ball            VARCHAR(8),
            cognitive_level VARCHAR(24),
            id_range        VARCHAR(32),
            subtopic_count  INTEGER,
            PRIMARY KEY (subject_id, slot_no)
        )""")
    return ozgarish


def xlsx_oqi():
    wb = openpyxl.load_workbook(MANBA, read_only=True, data_only=True)

    mavzular = []
    for r in list(wb["Mavzular"].iter_rows(values_only=True))[2:]:
        if r[0] is None:
            continue
        mavzular.append({"id": int(r[0]), "bolim": (r[1] or "").strip(),
                         "mavzu": (r[2] or "").strip(),
                         "qism": (r[3] or "").strip(),
                         "kod": (r[4] or "").strip()})

    usullar = []
    for r in list(wb["Misol turlari"].iter_rows(values_only=True))[2:]:
        if r[1] is None:
            continue
        usullar.append({"id": int(r[1]), "bolim": (r[2] or "").strip(),
                        "mavzu": (r[3] or "").strip(), "qism": (r[4] or "").strip(),
                        "usul": (r[5] or "").strip(), "shablon": (r[6] or "").strip(),
                        "namuna": (r[7] or "").strip(),
                        "daraja": (r[8] or "").strip(), "kod": (r[9] or "").strip(),
                        "tur": (r[10] or "").strip(),
                        "ball": ("" if r[11] is None else str(r[11])).strip()})

    orinlar = []
    for r in list(wb["Savol o'rni xaritasi"].iter_rows(values_only=True))[2:]:
        if r[0] is None:
            continue
        orinlar.append({"orin": int(r[0]), "bolim": (r[1] or "").strip(),
                        "tur": (r[2] or "").strip(),
                        "ball": ("" if r[3] is None else str(r[3])).strip(),
                        "daraja": (r[4] or "").strip(),
                        "diapazon": (r[5] or "").strip(),
                        "qamrov": r[6]})
    return mavzular, usullar, orinlar


def mavzu_kodi(mavzu_nomi: str) -> str:
    """'1.10 Yevropa rivojlangan...' -> 'tr_1_10'. Rasmiy kodga bog'lanadi."""
    bosh = mavzu_nomi.split(" ", 1)[0].strip()
    return "tr_" + bosh.replace(".", "_")


def yoz(db: sqlite3.Connection, mavzular, usullar, orinlar, yozamiz: bool) -> dict:
    stat = {"topic_yangi": 0, "topic_bor": 0, "subtopic_yangi": 0,
            "subtopic_bor": 0, "usul_yangi": 0, "usul_bor": 0, "orin": 0,
            "usul_bogsiz": 0}

    # ── topics ──────────────────────────────────────────────────
    tartib = []
    korilgan = set()
    for m in mavzular:
        if m["mavzu"] in korilgan:
            continue
        korilgan.add(m["mavzu"])
        tartib.append(m)

    topic_id = {}
    for i, m in enumerate(tartib, 1):
        kod = mavzu_kodi(m["mavzu"])
        bor = db.execute("SELECT id FROM topics WHERE code=?", (kod,)).fetchone()
        if bor:
            topic_id[m["mavzu"]] = bor[0]
            stat["topic_bor"] += 1
            continue
        stat["topic_yangi"] += 1
        if not yozamiz:
            topic_id[m["mavzu"]] = -i
            continue
        cur = db.execute(
            """INSERT INTO topics (code, name_uz_lat, name_uz_cyr, description,
                                   icon, "order", target_goal, subject_id,
                                   section_no, section)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (kod, m["mavzu"], m["mavzu"], None, IKONKA, i, MAQSAD, FAN_ID,
             BOLIMLAR.get(m["bolim"], 0), m["bolim"]))
        topic_id[m["mavzu"]] = cur.lastrowid

    # ── subtopics ───────────────────────────────────────────────
    # `source_id` = rasmiy hujjatdagi qism mavzu ID si. Usullar aynan shu
    # raqam orqali bog'lanadi — nom bo'yicha bog'lash xavfli, chunki
    # hujjatda bir xil nomli qism mavzular uchraydi.
    sub_id = {}
    tartib_hisob = {}
    for m in mavzular:
        tid = topic_id[m["mavzu"]]
        tartib_hisob[tid] = tartib_hisob.get(tid, 0) + 1
        bor = db.execute(
            "SELECT id FROM subtopics WHERE topic_id=? AND source_id=?",
            (tid, m["id"])).fetchone()
        if bor:
            sub_id[m["id"]] = bor[0]
            stat["subtopic_bor"] += 1
            continue
        stat["subtopic_yangi"] += 1
        if not yozamiz:
            sub_id[m["id"]] = -m["id"]
            continue
        cur = db.execute(
            """INSERT INTO subtopics (topic_id, name, "order", source_id, created_at)
               VALUES (?,?,?,?, datetime('now'))""",
            (tid, m["qism"], tartib_hisob[tid], m["id"]))
        sub_id[m["id"]] = cur.lastrowid

    # ── method_types ────────────────────────────────────────────
    usul_tartib = {}
    for u in usullar:
        stid = sub_id.get(u["id"])
        tid = topic_id.get(u["mavzu"])
        if stid is None or tid is None:
            # Bog'lanmagan usul JIMGINA tashlanmaydi — hisobga olinadi va
            # oxirida ko'rsatiladi. Nol bo'lishi kutiladi.
            stat["usul_bogsiz"] += 1
            continue
        usul_tartib[stid] = usul_tartib.get(stid, 0) + 1
        bor = db.execute(
            "SELECT id FROM method_types WHERE subtopic_id=? AND name=?",
            (stid, u["usul"])).fetchone()
        if bor:
            stat["usul_bor"] += 1
            continue
        stat["usul_yangi"] += 1
        if not yozamiz:
            continue
        db.execute(
            """INSERT INTO method_types
               (subtopic_id, topic_id, section_no, name, canonical_template,
                sample_solved, difficulty, frequency, "order", source_id,
                created_at, name_locked, cognitive_level, test_kind, ball_official)
               VALUES (?,?,?,?,?,?,?,?,?,?, datetime('now'), 1, ?,?,?)""",
            (stid, tid, BOLIMLAR.get(u["bolim"], 0), u["usul"], u["shablon"],
             u["namuna"], BALL_DARAJA.get(u["ball"], "O'rta (3/5)"),
             u["tur"] + " - " + u["ball"] + " ball", usul_tartib[stid], u["id"],
             u["daraja"], u["tur"], u["ball"]))

    # ── exam_slots ──────────────────────────────────────────────
    for o in orinlar:
        stat["orin"] += 1
        if not yozamiz:
            continue
        db.execute(
            """INSERT OR REPLACE INTO exam_slots
               (subject_id, slot_no, section, test_kind, ball, cognitive_level,
                id_range, subtopic_count) VALUES (?,?,?,?,?,?,?,?)""",
            (FAN_ID, o["orin"], o["bolim"], o["tur"], o["ball"], o["daraja"],
             o["diapazon"], o["qamrov"]))
    return stat


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="bazaga yozadi")
    a = p.parse_args()

    if not MANBA.exists():
        print("XATO: manba topilmadi:", MANBA)
        return 1

    db = sqlite3.connect(BAZA)

    bor = db.execute(
        "SELECT COUNT(*) FROM topics WHERE subject_id=?", (FAN_ID,)).fetchone()[0]
    print("Tarix mavzulari bazada hozir:", bor)

    # Sxema quruq yurishda ham kerak (`exam_slots` hali bo'lmasligi mumkin),
    # lekin quruq yurishda oxirida rollback qilinadi.
    ozgarish = sxema(db)
    if ozgarish:
        print("Sxema:", ", ".join(ozgarish), "(--yoz bo'lmasa qaytariladi)")

    mavzular, usullar, orinlar = xlsx_oqi()
    print("Manbada: %d qism mavzu qatori, %d usul, %d savol o'rni"
          % (len(mavzular), len(usullar), len(orinlar)))

    stat = yoz(db, mavzular, usullar, orinlar, a.yoz)

    if a.yoz:
        db.commit()
        print("YOZILDI.")
    else:
        db.rollback()
        print("QURUQ YURISH — hech narsa yozilmadi. Yozish uchun: --yoz")

    print("  mavzu:       yangi %d, mavjud %d" % (stat["topic_yangi"], stat["topic_bor"]))
    print("  qism mavzu:  yangi %d, mavjud %d" % (stat["subtopic_yangi"], stat["subtopic_bor"]))
    print("  usul:        yangi %d, mavjud %d" % (stat["usul_yangi"], stat["usul_bor"]))
    print("  savol o'rni: %d" % stat["orin"])
    if stat["usul_bogsiz"]:
        print("  DIQQAT: bog'lanmagan usul:", stat["usul_bogsiz"])
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
