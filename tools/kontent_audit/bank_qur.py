# -*- coding: utf-8 -*-
"""TARIX BANKI — bitta staging baza, har savol TASNIFI bilan.

Egasining 3- va 13-qarori: savol o'chirilmaydi, lekin tasnifi va
o'quvchiga ko'rinish huquqi aniq bo'ladi. Shuning uchun ilgari
yasalgan ikki senariy bazasi (`qatiy` / `kengaytir`) BITTA bazaga
birlashtirildi: ikki xil haqiqat manbasi bo'lmasin.

Baza: `data/rebuild/tarix_bank.db`

  savollar        har savol + tasnif + tasdiq + provenans + dalil
  ko_rinish       ko'rinadigan savollar ko'rinishi (VIEW)
  manba_daftar    manba fayl -> tasnif dalili
  partiya         import manifesti (57-band)

Ishchi baza FAQAT O'QILADI. Hech narsa o'chirilmaydi.
"""
from __future__ import annotations

import argparse
import io
import json
import sqlite3
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.kontent_audit import provenans as P  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SXEMA = """
CREATE TABLE savollar (
  id                INTEGER PRIMARY KEY,   -- ishchi bazadagi tests.id (ID SAQLANADI)
  topic_id          INTEGER NOT NULL,
  subject_id        INTEGER NOT NULL,
  taksonomiya       TEXT,                  -- 'tr_' tematik | 'trd_' darslik
  section_no        INTEGER,
  sinf              INTEGER,
  question_text     TEXT NOT NULL,
  options_json      TEXT NOT NULL,
  correct_option_id TEXT NOT NULL,
  explanation       TEXT,
  answer_kind       TEXT NOT NULL DEFAULT 'mcq',
  image_path        TEXT,
  manba_prefiksi    TEXT NOT NULL,
  manba_xom         TEXT,
  manba_fayl        TEXT,
  tasnif            TEXT NOT NULL,
  tasnif_dalili     TEXT NOT NULL,
  tasdiq            TEXT NOT NULL DEFAULT 'PENDING',
  oquvchiga         INTEGER NOT NULL,      -- 0/1, `provenans.oquvchiga_ochiqmi`
  nuqson_json       TEXT,
  jiddiylik         TEXT,
  karantin_sababi   TEXT,
  mazmun_xeshi      TEXT NOT NULL,
  dublikat_guruhi   TEXT,
  partiya           TEXT NOT NULL
);
CREATE INDEX ix_savollar_mavzu   ON savollar (topic_id);
CREATE INDEX ix_savollar_tasnif  ON savollar (tasnif);
CREATE INDEX ix_savollar_ochiq   ON savollar (oquvchiga);
-- Dublikat NUSXASI ham shu jadvalda qoladi (o'chirilmaydi, 2-band),
-- shuning uchun `mazmun_xeshi` butun jadvalda yakka emas. Kafolat
-- shundan tor va aynan kerakli joyda: BITTA mazmun o'quvchiga IKKI
-- marta chiqmaydi.
CREATE UNIQUE INDEX ux_savollar_ochiq_xesh
  ON savollar (mazmun_xeshi) WHERE oquvchiga = 1;

CREATE VIEW ko_rinish AS
  SELECT * FROM savollar WHERE oquvchiga = 1;

CREATE TABLE manba_daftar (
  prefiks   TEXT PRIMARY KEY,
  tasnif    TEXT NOT NULL,
  dalil     TEXT NOT NULL,
  manba_fayl TEXT,
  savol     INTEGER NOT NULL
);

CREATE TABLE partiya (
  id            TEXT PRIMARY KEY,
  manba_baza    TEXT,
  boshlandi     TEXT,
  tugadi        TEXT,
  jami          INTEGER,
  oquvchiga     INTEGER,
  dublikat      INTEGER,
  kod_versiyasi TEXT
);
"""

# `section_no` -> sinf. FAQAT TARIXDA ma'noli: 61 -> 6, 71/72 -> 7 …
# 111/112 -> 11. Fizikada `section_no` sinf emas, BO'LIM raqami
# (0..15 — «Kinematika», «Dinamika» …), shuning uchun u yerda sinf
# umuman yo'q va NULL qoladi. Aks holda 15-bo'lim «1-sinf» bo'lib
# yozilardi.
TARIX = 5


def _sinf(section_no, fan: int) -> int | None:
    if fan != TARIX or not section_no:
        return None
    s = str(int(section_no))
    return int(s[:2]) if s.startswith("1") and len(s) == 3 else int(s[0])


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--fan", type=int, default=5)
    p.add_argument("--nuqsonlar", required=True)
    p.add_argument("--chiqish", required=True)
    p.add_argument("--partiya", default=None)
    a = p.parse_args(argv)

    partiya = a.partiya or datetime.utcnow().strftime("T%Y%m%d_%H%M%S")
    try:
        kod = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True).stdout.strip() or "?"
    except Exception:
        kod = "?"

    nuqson = {}
    for l in io.open(a.nuqsonlar, encoding="utf-8"):
        r = json.loads(l)
        nuqson[r["id"]] = r

    guruh_fayli = Path(a.nuqsonlar).with_name(
        Path(a.nuqsonlar).stem + "_dublikat_guruhlari.json")
    xesh_guruhi = {}
    if guruh_fayli.exists():
        g = json.load(io.open(guruh_fayli, encoding="utf-8"))
        for h, idlar in g.get("aniq", {}).items():
            for i in idlar:
                xesh_guruhi[i] = "aniq:" + h[:12]
        for b, idlar in g.get("yaqin", {}).items():
            for i in idlar:
                xesh_guruhi.setdefault(i, "yaqin:" + b)

    src = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    src.row_factory = sqlite3.Row
    mavzu = {r["id"]: r for r in src.execute(
        "select id, code, section_no from topics")}

    chiqish = Path(a.chiqish)
    chiqish.parent.mkdir(parents=True, exist_ok=True)
    if chiqish.exists():
        chiqish.unlink()          # 30-band: idempotent qayta yasash
    dst = sqlite3.connect(chiqish)
    dst.executescript(SXEMA)

    savollar = [dict(r) for r in src.execute(
        """select t.* from tests t join topics tp on tp.id=t.topic_id
           where tp.subject_id=? order by t.id""", (a.fan,))]

    boshlandi = datetime.utcnow().isoformat(timespec="seconds")
    sanoq = Counter()
    ochiq = dubl = 0
    korilgan: set[str] = set()
    prefiks_sanoq = Counter()

    for q in savollar:
        r = nuqson.get(q["id"], {})
        kodlar = list(r.get("nuqson") or [])
        jid = r.get("jiddiylik", "?")
        xesh = r.get("mazmun_xeshi") or ""
        pref = (q.get("source") or "(bosh)").split(":")[0]
        tasnif, dalil, manba_fayl = P.tasnifla(pref)
        prefiks_sanoq[pref] += 1

        karantin_sababi = None

        # 1) Struktura nuqsoni HAR QANDAY tasnifdan ustun turadi:
        #    kaliti yo'q savol mashq uchun ham yaramaydi.
        if jid in ("CRITICAL", "HIGH"):
            karantin_sababi = "STRUKTURA_" + jid
            tasnif = P.QUARANTINED
            dalil = f"{dalil} | struktura nuqsoni: {', '.join(kodlar)}"
        elif tasnif == P.QUARANTINED:
            karantin_sababi = "PROVENANS_YOQ"
        elif tasnif == P.SOURCE_UNRESOLVED:
            karantin_sababi = "PROVENANS_DAFTARI_YOQ"

        # 2) Aniq dublikat: ikkinchi nusxa karantinga, birinchisi qoladi.
        if xesh and xesh in korilgan:
            karantin_sababi = "DUBLIKAT"
            tasnif = P.QUARANTINED
            dubl += 1
        elif xesh:
            korilgan.add(xesh)

        tasdiq = P.TASDIQ_YOQ
        koradi = P.oquvchiga_ochiqmi(tasnif, tasdiq)
        if koradi:
            ochiq += 1
        sanoq[tasnif] += 1

        m = mavzu.get(q["topic_id"], {})
        kod_mavzu = (m["code"] if m else "") or ""
        opts = q.get("options")
        dst.execute(
            "insert into savollar (id, topic_id, subject_id, taksonomiya,"
            " section_no, sinf, question_text, options_json, correct_option_id,"
            " explanation, answer_kind, image_path, manba_prefiksi, manba_xom,"
            " manba_fayl, tasnif, tasnif_dalili, tasdiq, oquvchiga, nuqson_json,"
            " jiddiylik, karantin_sababi, mazmun_xeshi, dublikat_guruhi, partiya)"
            " values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (q["id"], q["topic_id"], a.fan,
             "trd_" if kod_mavzu.startswith("trd_") else
             "tr_" if kod_mavzu.startswith("tr_") else "?",
             m["section_no"] if m else None,
             _sinf(m["section_no"] if m else None, a.fan),
             q.get("question_text") or "",
             opts if isinstance(opts, str) else json.dumps(opts, ensure_ascii=False),
             q.get("correct_option_id") or "",
             q.get("explanation"), q.get("answer_kind") or "mcq",
             q.get("image_path"), pref, q.get("source"), manba_fayl,
             tasnif, dalil, tasdiq, 1 if koradi else 0,
             json.dumps(kodlar, ensure_ascii=False), jid, karantin_sababi,
             xesh or f"xeshsiz:{q['id']}", xesh_guruhi.get(q["id"]), partiya))

    for pref, soni in prefiks_sanoq.items():
        t, d, f = P.tasnifla(pref)
        dst.execute("insert into manba_daftar (prefiks, tasnif, dalil,"
                    " manba_fayl, savol) values (?,?,?,?,?)",
                    (pref, t, d, f, soni))

    dst.execute("insert into partiya (id, manba_baza, boshlandi, tugadi, jami,"
                " oquvchiga, dublikat, kod_versiyasi) values (?,?,?,?,?,?,?,?)",
                (partiya, str(a.baza), boshlandi,
                 datetime.utcnow().isoformat(timespec="seconds"),
                 len(savollar), ochiq, dubl, kod))
    dst.commit()

    for t in ("pragma quick_check", "pragma foreign_key_check"):
        print(f"{t}: {dst.execute(t).fetchall() or 'OK'}")

    print(f"\npartiya: {partiya}   manbadagi savol: {len(savollar)}")
    print("\n-- tasnif bo'yicha --")
    for t in P.TASNIFLAR:
        if sanoq.get(t):
            ko = "ko'rinadi" if P.OQUVCHIGA_KORINADI[t] else "KO'RINMAYDI"
            print(f"{sanoq[t]:>6}  {t:<18} {ko}")
    print(f"\nO'QUVCHIGA OCHIQ: {ochiq}")
    print(f"HISOB: {sum(sanoq.values())} = {len(savollar)} "
          f"{'YOPILDI' if sum(sanoq.values()) == len(savollar) else 'YOPILMADI!'}")

    print("\n-- karantin sabablari --")
    for r in dst.execute("select karantin_sababi, count(*) from savollar"
                         " where karantin_sababi is not null group by 1"
                         " order by 2 desc"):
        print(f"{r[1]:>6}  {r[0]}")
    dst.close()
    print(f"\n-> {chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
