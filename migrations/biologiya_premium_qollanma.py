# -*- coding: utf-8 -*-
"""Biologiya PREMIUM qo'llanmasi (5–11-sinf, 364 dars) — darslik tuzilmasi va nazariya.

Egasining qarori (04.10.2026): tarixdagi kabi DARSLIK bo'yicha — har dars yangi mavzu,
nazariya hozir chiqariladi (ekspert ro'yxati `PREMIUM_QOLLANMA/00_INDEX/EKSPERT_UCHUN.md`
keyin ko'riladi). Mavjud 3 ta MS mavzusi (B03.M01, B04.M03, B04.M04) va ulardagi testlarga
TEGILMAYDI.

Manba: `FANLAR/biologiya/PREMIUM_QOLLANMA/<NN>_sinf/<NNN>_<slug>/{NNN.pdf, meta.json}`.

Moslashtirish (`seed_tarix_darslik.py` bilan bir xil sxema):

    dars           -> topics      code=bio_<sinf>_<NNN>, section_no=<sinf>1,
                                  section="<sinf>-sinf. <kitob>", "order"=1000+tartib
    dars (o'zi)    -> subtopics   bitta qism (darsning o'z nomi), source_id=80000+tartib
    qism           -> method_types (mutaxassis paneli va test zanjiri uchun)
    NNN.pdf        -> data/nazariya_tex/mavzu-<topic_id>_bio<sinf>-<NNN>.pdf
                      + qism_indeks.json[subtopic_id] (bot nazariyani shu indeksdan oladi)

`order` 1000 dan: MS mavzularining tartibi 301–404 — ular ilgarigidek birinchi turadi.
`source_id` 80000 dan: production'da eng kattasi 70143 (04.10.2026).

    python -m migrations.biologiya_premium_qollanma --baza data/ai_ustoz.db               # quruq
    python -m migrations.biologiya_premium_qollanma --baza data/ai_ustoz.db --yoz
    python -m migrations.biologiya_premium_qollanma --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
MANBA = ILDIZ / "FANLAR" / "biologiya" / "PREMIUM_QOLLANMA"
NAZARIYA = ILDIZ / "data" / "nazariya_tex"

FAN_ID = 7
IKONKA = "🧬"
MAQSAD = "both"
TARTIB_BOSHI = 1000
OFFSET = 80000
NOM_MAKS = 128
PREFIKS = "bio_"


def darslar(manba: Path) -> list[dict]:
    """Hamma sinf papkalari -> tartiblangan dars ro'yxati."""
    natija = []
    for papka in sorted(manba.glob("[01][0-9]_sinf"), key=lambda p: int(p.name[:2])):
        for d in sorted(papka.iterdir(), key=lambda p: p.name):
            if not (d.is_dir() and d.name[:3].isdigit()):
                continue
            m = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            pdf = d / f"{d.name[:3]}.pdf"
            if not pdf.is_file():
                raise SystemExit(f"✗ PDF yo'q: {pdf}")
            natija.append({"sinf": int(m["sinf"]), "nnn": d.name[:3], "nom": " ".join(m["mavzu"].split()),
                           "kitob": m["kitob"], "pdf": pdf})
    for i, d in enumerate(natija, 1):
        d["tartib"] = i
    return natija


def _zaxira(baza: Path, vaqt: str) -> Path:
    yol = baza.with_name(f"{baza.name}.bio_qollanma_{vaqt}.bak")
    s, z = sqlite3.connect(baza), sqlite3.connect(yol)
    with z:
        s.backup(z)
    z.close()
    s.close()
    return yol


def yoz(baza: Path, manba: Path, nazariya: Path, yozamiz: bool) -> dict:
    royxat = darslar(manba)
    db = sqlite3.connect(baza)
    indeks_yol = nazariya / "qism_indeks.json"
    indeks = json.loads(indeks_yol.read_text(encoding="utf-8")) if indeks_yol.exists() else {}
    stat = {"dars": len(royxat), "mavzu_yangi": 0, "mavzu_bor": 0, "qism_yangi": 0, "usul_yangi": 0,
            "pdf": 0}
    vaqt = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    holat = {"vaqt": vaqt, "mavzular": [], "qismlar": [], "usullar": [], "fayllar": [], "indeks": []}
    if yozamiz:
        holat["zaxira"] = str(_zaxira(baza, vaqt))
        shutil.copy2(indeks_yol, indeks_yol.with_name(f"qism_indeks.json.bio_{vaqt}.bak"))

    for d in royxat:
        kod = f"{PREFIKS}{d['sinf']}_{d['nnn']}"
        nom = d["nom"][:NOM_MAKS]
        sec_no, sec = d["sinf"] * 10 + 1, f"{d['sinf']}-sinf. {d['kitob']}"
        bor = db.execute("SELECT id FROM topics WHERE code=?", (kod,)).fetchone()
        if bor:
            tid = bor[0]
            stat["mavzu_bor"] += 1
        else:
            stat["mavzu_yangi"] += 1
            if not yozamiz:                       # quruq: qism, usul va PDF ham yangi bo'ladi
                stat["qism_yangi"] += 1
                stat["usul_yangi"] += 1
                stat["pdf"] += 1
                continue
            tid = db.execute(
                """INSERT INTO topics (code, name_uz_lat, name_uz_cyr, description, icon, "order",
                       target_goal, subject_id, section_no, section) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (kod, nom, nom, None, IKONKA, TARTIB_BOSHI + d["tartib"], MAQSAD, FAN_ID, sec_no, sec)).lastrowid
            holat["mavzular"].append(tid)

        src = OFFSET + d["tartib"]
        sid = db.execute("SELECT id FROM subtopics WHERE topic_id=? AND source_id=?", (tid, src)).fetchone()
        if sid:
            sid = sid[0]
        else:
            stat["qism_yangi"] += 1
            if not yozamiz:
                stat["usul_yangi"] += 1
                stat["pdf"] += 1
                continue
            sid = db.execute("""INSERT INTO subtopics (topic_id, name, "order", source_id, created_at)
                                VALUES (?,?,1,?, datetime('now'))""", (tid, nom, src)).lastrowid
            holat["qismlar"].append(sid)
        if not db.execute("SELECT 1 FROM method_types WHERE subtopic_id=? AND name=?", (sid, nom)).fetchone():
            stat["usul_yangi"] += 1
            if yozamiz:
                holat["usullar"].append(db.execute(
                    """INSERT INTO method_types (subtopic_id, topic_id, section_no, name, "order",
                           created_at, name_locked) VALUES (?,?,?,?,1, datetime('now'), 1)""",
                    (sid, tid, sec_no, nom)).lastrowid)

        fayl = f"mavzu-{tid}_bio{d['sinf']}-{d['nnn']}.pdf"
        stat["pdf"] += 1
        if yozamiz:
            if not (nazariya / fayl).exists():
                holat["fayllar"].append(fayl)
            shutil.copy2(d["pdf"], nazariya / fayl)
            if indeks.get(str(sid)) != fayl:
                holat["indeks"].append([str(sid), indeks.get(str(sid))])
                indeks[str(sid)] = fayl

    if yozamiz:
        db.commit()
        indeks_yol.write_text(json.dumps(indeks, ensure_ascii=False, indent=0), encoding="utf-8")
        # Hech narsa yaratilmagan/almashtirilmagan qayta ishga tushirish holat qoldirmaydi —
        # aks holda `--orqaga` shu bo'sh holatni «oxirgi» deb olib, haqiqiy yuklashni qaytarmasdi.
        if any(holat[k] for k in ("mavzular", "qismlar", "usullar", "fayllar", "indeks")):
            baza.with_name(f"{baza.stem}.bio_qollanma_holat_{vaqt}.json").write_text(
                json.dumps(holat, ensure_ascii=False), encoding="utf-8")
    db.close()
    return stat


def orqaga(baza: Path, nazariya: Path) -> None:
    """Qaytarilmagan HAMMA yuklashni (yangisidan eskisiga) qaytaradi."""
    holatlar = sorted(h for h in baza.parent.glob(f"{baza.stem}.bio_qollanma_holat_*.json")
                      if "qaytarilgan" not in h.name)
    if not holatlar:
        raise SystemExit("✗ holat fayli yo'q")
    for h in reversed(holatlar):
        _orqaga_bitta(baza, nazariya, h)


def _orqaga_bitta(baza: Path, nazariya: Path, holat_yol: Path) -> None:
    """Bitta yuklashni qaytaradi: indeks, fayllar, yaratilgan qatorlar.

    Mavzuga test, dars (video) yoki o'quvchi izi bog'langan bo'lsa qator O'CHIRILMAYDI —
    faqat nazariya indeksdan olinadi va bu xabar qilinadi."""
    h = json.loads(holat_yol.read_text(encoding="utf-8"))
    indeks_yol = nazariya / "qism_indeks.json"
    indeks = json.loads(indeks_yol.read_text(encoding="utf-8"))
    for sid, eski in h["indeks"]:
        if eski is None:
            indeks.pop(sid, None)
        else:
            indeks[sid] = eski
    indeks_yol.write_text(json.dumps(indeks, ensure_ascii=False, indent=0), encoding="utf-8")
    for f in h["fayllar"]:
        (nazariya / f).unlink(missing_ok=True)
    db = sqlite3.connect(baza)
    # Mavzu yoki uning qismiga bog'langan HAR QANDAY jadval (test, video, o'quvchi izi…)
    bogliq = []
    for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        if t in ("topics", "subtopics", "method_types"):
            continue
        ustun = {r[1] for r in db.execute(f'PRAGMA table_info("{t}")')}
        bogliq += [(t, u) for u in ("topic_id", "subtopic_id") if u in ustun]
    qoldi = 0
    for tid in h["mavzular"]:
        band = 0
        for t, u in bogliq:
            shart = "=?" if u == "topic_id" else " IN (SELECT id FROM subtopics WHERE topic_id=?)"
            band += db.execute(f'SELECT COUNT(*) FROM "{t}" WHERE {u}{shart}', (tid,)).fetchone()[0]
        if band:
            qoldi += 1
            continue
        db.execute("DELETE FROM method_types WHERE topic_id=?", (tid,))
        db.execute("DELETE FROM subtopics WHERE topic_id=?", (tid,))
        db.execute("DELETE FROM topics WHERE id=?", (tid,))
    db.commit()
    db.close()
    holat_yol.rename(holat_yol.with_name(holat_yol.stem + ".qaytarilgan.json"))
    print(f"↺ qaytarildi: {len(h['indeks'])} indeks yozuvi, {len(h['fayllar'])} fayl; "
          f"{len(h['mavzular']) - qoldi} mavzu o'chirildi, {qoldi} tasi bog'langani uchun qoldirildi")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--manba", default=str(MANBA))
    p.add_argument("--nazariya", default=str(NAZARIYA))
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--orqaga", action="store_true")
    a = p.parse_args(argv)
    baza, nazariya = Path(a.baza), Path(a.nazariya)
    if a.orqaga:
        orqaga(baza, nazariya)
        return 0
    s = yoz(baza, Path(a.manba), nazariya, a.yoz)
    print(f"Dars: {s['dars']}  mavzu yangi {s['mavzu_yangi']}, bor {s['mavzu_bor']}; "
          f"qism yangi {s['qism_yangi']}; usul yangi {s['usul_yangi']}; PDF {s['pdf']}")
    if not a.yoz:
        print("(quruq rejim — hech narsa yozilmadi; --yoz bering)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
