# -*- coding: utf-8 -*-
"""Fizika taksonomiyasini INOVA mundarijasiga o'tkazadi.

NEGA. Botdagi Fizika 22 ta yirik mavzudan iborat edi (`fz01_001` …
`fz05_022`). Canonical taksonomiya esa `fanlar/fizika/INOVA_mundarija.xlsx`
dagi 143 mavzu va 15 bo'lim — Excel va bot bir xil bo'lishi shart.

NIMA QILADI (bitta tranzaksiyada):
  1. 143 mavzu: `code='fzi_NNN'`, nom va bo'lim Excel'dan AYNAN
     (qisqartirilmaydi, "tuzatilmaydi"); `section_no` = bo'limning
     paydo bo'lish tartibi.
  2. Har mavzuga bitta qism mavzu (INOVAda qismiy mavzu yo'q),
     `source_id = 70000 + N`.
  3. Usul turlari = workbookdagi `\\misolturi` sarlavhalari
     (`name_locked=1`); sarlavhasiz savollar uchun «Umumiy» usul.
  4. Eski `fz0*` mavzular ARXIVGA: `section_no=0` (o'chirilmaydi —
     `test_attempts` va `user_topic_progress` bog'lanishi saqlanadi).
  5. Eski Fizika videolari (`lessons`) — `crosswalk.csv` YAGONA yangi
     mavzu bersa, o'sha mavzuga ko'chiriladi; aks holda joyida qoladi.
  6. `users.placement_weak` dan eski Fizika mavzu nomlari olib
     tashlanadi (arxiv mavzuni «zaif» deb tavsiya qilmasin).

Savollarni bu skript YOZMAYDI — `migrations/fizika_inova_import.py`.

    python migrations/fizika_inova_taksonomiya.py            # quruq: ko'rsatadi
    python migrations/fizika_inova_taksonomiya.py --yoz      # zaxira + yozadi
    python migrations/fizika_inova_taksonomiya.py --qaytar   # arxiv/video/placement ni qaytaradi
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from migrations._zaxira import BAZA, hisobot, qatorlar, solishtir, zaxira_ol  # noqa: E402

FIZIKA = 4
EXCEL = ILDIZ / "fanlar" / "fizika" / "INOVA_mundarija.xlsx"
MUNDARIJA = ILDIZ / "fanlar" / "fizika" / "PREMIUM_INNOVA" / "00_INDEX" / "innova_mundarija.json"
CROSSWALK = ILDIZ / "fanlar" / "fizika" / "PREMIUM_INNOVA" / "00_INDEX" / "crosswalk.csv"
SAVOLLAR = ILDIZ / "data" / "fanlar" / "fizika" / "03_test_baza" / "inova_savollar.jsonl"
QAYTARISH = Path(__file__).with_name("fizika_inova_taksonomiya_qaytarish.json")

KOD = "fzi_%03d"
ESKI_KOD = re.compile(r"^fz0\d_\d{3}$")
QISM_OFFSET = 70000
ESKI_QISM_OFFSET = 10000
UMUMIY = "Umumiy"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def usul_nomi(misolturi: str | None) -> str:
    """`\\misolturi` sarlavhasidan usul nomi (import skripti ham shuni ishlatadi)."""
    if not misolturi:
        return UMUMIY
    s = misolturi
    try:
        from bot.services.kontent.latex_render import to_unicode_inline
        s = to_unicode_inline(s)
    except Exception:
        s = re.sub(r"\\[a-zA-Z]+\s*", " ", s)
    s = s.replace("$", "").replace("{", "").replace("}", "")
    s = s.replace("``", "«").replace("''", "»").replace("~", " ")
    s = " ".join(s.split())
    return s[:300] or UMUMIY


def excel_qatorlari() -> list[dict]:
    import openpyxl

    wb = openpyxl.load_workbook(EXCEL, read_only=True)
    rows = list(wb["Mundarija"].iter_rows(values_only=True))
    bosh = list(rows[0])
    iN, iB, iM = bosh.index("N"), bosh.index("Bo'lim"), bosh.index("Mavzu")
    mund = json.load(io.open(MUNDARIJA, encoding="utf-8"))
    chiqish = []
    bolimlar: list[str] = []
    for i, r in enumerate(rows[1:]):
        if r[iM] is None:
            continue
        j = mund[len(chiqish)]
        if (r[iM] or "").strip() != (j["mavzu"] or "").strip():
            raise SystemExit("Excel va innova_mundarija.json mos emas: %r / %r"
                             % (r[iM], j["mavzu"]))
        bolim = (r[iB] or "").strip()
        if bolim not in bolimlar:
            bolimlar.append(bolim)
        chiqish.append({"n": len(chiqish) + 1, "canonical_id": j["canonical_id"],
                        "excel_n": r[iN], "bolim": bolim,
                        "section_no": bolimlar.index(bolim) + 1,
                        "mavzu": r[iM].strip()})
    if len(chiqish) != 143:
        raise SystemExit("Excel'da 143 mavzu kutilgan, %d topildi" % len(chiqish))
    return chiqish


def usullar_boyicha() -> dict[str, list[str]]:
    """canonical_id -> usul nomlari (paydo bo'lish tartibida)."""
    natija: dict[str, list[str]] = {}
    for q in io.open(SAVOLLAR, encoding="utf-8"):
        y = json.loads(q)
        ro = natija.setdefault(y["canonical_id"], [])
        nom = usul_nomi(y.get("misolturi"))
        if nom not in ro:
            ro.append(nom)
    return natija


def reja(conn: sqlite3.Connection) -> dict:
    mavzular = excel_qatorlari()
    usullar = usullar_boyicha()
    eski = conn.execute(
        "SELECT id, code, name_uz_lat, section_no FROM topics WHERE subject_id=?",
        (FIZIKA,)).fetchall()
    eski = [e for e in eski if ESKI_KOD.match(e[1] or "")]
    return {"mavzular": mavzular, "usullar": usullar, "eski": eski}


def yoz(conn: sqlite3.Connection, r: dict) -> dict:
    c = conn.cursor()
    hisob = {"mavzu_yangi": 0, "mavzu_yangilandi": 0, "qism": 0, "usul": 0,
             "arxiv": 0, "video": 0, "video_qoldi": 0, "placement": 0}
    qaytarish = {"arxiv": [], "video": [], "placement": []}
    yangi_id: dict[str, tuple[int, int]] = {}

    for m in r["mavzular"]:
        kod = KOD % m["n"]
        nom = m["mavzu"][:128]
        bolim = m["bolim"][:64]
        row = c.execute("SELECT id FROM topics WHERE code=?", (kod,)).fetchone()
        if row:
            tid = row[0]
            c.execute("""UPDATE topics SET name_uz_lat=?, name_uz_cyr=?, "order"=?,
                         section_no=?, section=?, subject_id=?, target_goal='sertifikat'
                         WHERE id=?""",
                      (nom, nom, m["n"], m["section_no"], bolim, FIZIKA, tid))
            hisob["mavzu_yangilandi"] += 1
        else:
            c.execute("""INSERT INTO topics (code, name_uz_lat, name_uz_cyr, icon, "order",
                         target_goal, subject_id, section_no, section)
                         VALUES (?,?,?,?,?,?,?,?,?)""",
                      (kod, nom, nom, "📚", m["n"], "sertifikat", FIZIKA,
                       m["section_no"], bolim))
            tid = c.lastrowid
            hisob["mavzu_yangi"] += 1

        src = QISM_OFFSET + m["n"]
        begona = c.execute("SELECT topic_id FROM subtopics WHERE source_id=? AND topic_id!=?",
                           (src, tid)).fetchone()
        if begona:
            raise SystemExit("subtopics.source_id=%d boshqa mavzuda band (topic %d)"
                             % (src, begona[0]))
        row = c.execute("SELECT id FROM subtopics WHERE topic_id=? AND source_id=?",
                        (tid, src)).fetchone()
        if row:
            sid = row[0]
            c.execute("UPDATE subtopics SET name=?, \"order\"=1 WHERE id=?", (nom, sid))
        else:
            c.execute("""INSERT INTO subtopics (topic_id, name, "order", source_id, created_at)
                         VALUES (?,?,1,?,datetime('now'))""", (tid, m["mavzu"][:256], src))
            sid = c.lastrowid
            hisob["qism"] += 1
        yangi_id[m["canonical_id"]] = (tid, sid)

        nomlar = r["usullar"].get(m["canonical_id"], []) or [UMUMIY]
        for k, un in enumerate(nomlar, 1):
            row = c.execute("SELECT id FROM method_types WHERE subtopic_id=? AND name=?",
                            (sid, un)).fetchone()
            if row:
                c.execute("""UPDATE method_types SET "order"=?, section_no=?, topic_id=?
                             WHERE id=?""", (k, m["section_no"], tid, row[0]))
            else:
                c.execute("""INSERT INTO method_types (subtopic_id, topic_id, section_no, name,
                             "order", name_locked, created_at)
                             VALUES (?,?,?,?,?,1,datetime('now'))""",
                          (sid, tid, m["section_no"], un, k))
                hisob["usul"] += 1

    # Eski 22 mavzu — arxiv
    for tid, kod, nom, sec in r["eski"]:
        if sec:
            qaytarish["arxiv"].append({"id": tid, "section_no": sec})
            c.execute("UPDATE topics SET section_no=0 WHERE id=?", (tid,))
            hisob["arxiv"] += 1

    # Videolar: crosswalk yagona moslik bersa
    cw: dict[int, set] = {}
    for row in csv.DictReader(io.open(CROSSWALK, encoding="utf-8-sig")):
        if row["old_id"].isdigit():
            cw.setdefault(int(row["old_id"]), set()).add(row["canonical_id"])
    eski_idlar = [e[0] for e in r["eski"]]
    if eski_idlar:
        ph = ",".join("?" * len(eski_idlar))
        for lid, ltid, lsid, src in c.execute(
                "SELECT l.id, l.topic_id, l.subtopic_id, s.source_id FROM lessons l "
                "LEFT JOIN subtopics s ON s.id=l.subtopic_id "
                "WHERE l.topic_id IN (%s)" % ph, eski_idlar).fetchall():
            mos = cw.get((src or 0) - ESKI_QISM_OFFSET, set())
            if len(mos) == 1 and next(iter(mos)) in yangi_id:
                ntid, nsid = yangi_id[next(iter(mos))]
                qaytarish["video"].append({"id": lid, "topic_id": ltid, "subtopic_id": lsid})
                c.execute("UPDATE lessons SET topic_id=?, subtopic_id=? WHERE id=?",
                          (ntid, nsid, lid))
                hisob["video"] += 1
            else:
                hisob["video_qoldi"] += 1

    # placement_weak: eski Fizika nomlari
    eski_nomlar = {e[2] for e in r["eski"]}
    for uid, pw in c.execute(
            "SELECT id, placement_weak FROM users WHERE placement_weak IS NOT NULL "
            "AND placement_weak NOT IN ('', '[]')").fetchall():
        try:
            royxat = json.loads(pw)
        except Exception:
            continue
        yangi = [x for x in royxat if x not in eski_nomlar]
        if len(yangi) != len(royxat):
            qaytarish["placement"].append({"id": uid, "placement_weak": pw})
            c.execute("UPDATE users SET placement_weak=? WHERE id=?",
                      (json.dumps(yangi, ensure_ascii=False), uid))
            hisob["placement"] += 1

    hisob["_qaytarish"] = qaytarish
    return hisob


def qaytar(conn: sqlite3.Connection) -> None:
    if not QAYTARISH.exists():
        raise SystemExit("Qaytarish fayli yo'q: %s" % QAYTARISH)
    q = json.load(io.open(QAYTARISH, encoding="utf-8"))
    c = conn.cursor()
    for a in q["arxiv"]:
        c.execute("UPDATE topics SET section_no=? WHERE id=?", (a["section_no"], a["id"]))
    for v in q["video"]:
        c.execute("UPDATE lessons SET topic_id=?, subtopic_id=? WHERE id=?",
                  (v["topic_id"], v["subtopic_id"], v["id"]))
    for p in q["placement"]:
        c.execute("UPDATE users SET placement_weak=? WHERE id=?", (p["placement_weak"], p["id"]))
    # Yangi mavzular yashiriladi (o'chirilmaydi)
    c.execute("UPDATE topics SET section_no=0 WHERE subject_id=? AND code LIKE 'fzi!_%' ESCAPE '!'",
              (FIZIKA,))
    print("qaytarildi: arxiv %d, video %d, placement %d; yangi fzi_* yashirildi"
          % (len(q["arxiv"]), len(q["video"]), len(q["placement"])))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yoz", action="store_true")
    ap.add_argument("--qaytar", action="store_true")
    ap.add_argument("--baza", default=str(BAZA))
    a = ap.parse_args()

    if a.yoz or a.qaytar:
        print("zaxira:", zaxira_ol(a.baza))
    conn = sqlite3.connect(a.baza)
    oldin = qatorlar(conn)
    conn.execute("BEGIN")
    try:
        if a.qaytar:
            qaytar(conn)
        else:
            r = reja(conn)
            print("Excel mavzu: %d | bo'lim: %d | eski fz0* mavzu: %d"
                  % (len(r["mavzular"]), len({m["bolim"] for m in r["mavzular"]}),
                     len(r["eski"])))
            h = yoz(conn, r)
            q = h.pop("_qaytarish")
            print("natija:", h)
            if a.yoz:
                io.open(QAYTARISH, "w", encoding="utf-8").write(
                    json.dumps(q, ensure_ascii=False, indent=1))
    except BaseException:
        conn.rollback()
        raise
    keyin = qatorlar(conn)
    xatolar = solishtir(oldin, keyin)
    if xatolar:
        conn.rollback()
        print("TO'XTADI — qatorlar kamaydi:", xatolar)
        return 2
    if a.yoz or a.qaytar:
        conn.commit()
        print(hisobot(oldin, keyin))
    else:
        conn.rollback()
        print("(quruq ishga tushirish — hech narsa yozilmadi; --yoz bilan yozing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
