# -*- coding: utf-8 -*-
"""Geografiya PREMIUM qo'llanmasi (9 kitob, 434 dars) — darslik tuzilmasi va nazariya, 06.10.2026.

Egasining so'rovi (06.10.2026): «serverda botda geografiyani ishga tushir, nazariya testlar ham».
Sxema biologiya bilan bir xil (`biologiya_premium_qollanma.py`):

    dars           -> topics      code=geo_<kitob>_<NNN>, section_no/section — KITOBLAR dan,
                                  "order"=1000+tartib
    dars (o'zi)    -> subtopics   bitta qism, source_id=90000+tartib
    qism           -> method_types
    NNN.pdf        -> data/nazariya_tex/mavzu-<topic_id>_geo<kitob>-<NNN>.pdf + qism_indeks.json

Manba ikki xil:
  * lokal: `FANLAR/geografiya/PREMIUM_QOLLANMA/<kitob>_sinf/<NNN>_<slug>/<NNN>.{pdf,tex}`
    (`--tayyorla` paket quradi: `migrations/geografiya_qollanma_20261006/{darslar.json, <kitob>-<NNN>.pdf}`);
  * server: shu paket (`--manba` sukut bo'yicha paket papkasi).
Dars nomi — PDF dagi `\mavzusarlavha` sarlavhasi (kitobga yig'ishdagi `05_kitob.py::sarlavha` bilan bir xil).
`source_id` 90000 dan: production'da eng kattasi 80364 (06.10.2026).

    python -m migrations.geografiya_premium_qollanma --tayyorla                          # lokal
    python -m migrations.geografiya_premium_qollanma --baza data/ai_ustoz.db               # quruq
    python -m migrations.geografiya_premium_qollanma --baza data/ai_ustoz.db --yoz
    python -m migrations.geografiya_premium_qollanma --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
QOLLANMA = ILDIZ / "FANLAR" / "geografiya" / "PREMIUM_QOLLANMA"
MANBA = ILDIZ / "migrations" / "geografiya_qollanma_20261006"
NAZARIYA = ILDIZ / "data" / "nazariya_tex"

FAN_ID = 9
IKONKA = "🌍"
MAQSAD = "both"
TARTIB_BOSHI = 1000
OFFSET = 90000
NOM_MAKS = 128
PREFIKS = "geo_"

# kitob kodi -> (section_no, bo'lim nomi). Tartib — o'quv yo'li tartibi.
KITOBLAR = {
    "05": (51, "5-sinf. Tabiiy geografiya boshlang‘ich kursi"),
    "06": (61, "6-sinf. Materiklar va okeanlar tabiiy geografiyasi (2017 darsligi)"),
    "07": (71, "7-sinf. Materiklar va okeanlar tabiiy geografiyasi (2022 darsligi)"),
    "07b": (72, "7-sinf. O‘rta Osiyo va O‘zbekiston tabiiy geografiyasi (2017 darsligi)"),
    "08": (81, "8-sinf. O‘zbekistonning iqtisodiy va ijtimoiy geografiyasi"),
    "09": (91, "9-sinf. Jahonning iqtisodiy va ijtimoiy geografiyasi"),
    "10": (101, "10-sinf. Jahon iqtisodiy va ijtimoiy geografiyasi"),
    "AV": (121, "Amaliy mashg‘ulotlar (M. Avezov, M. Mirakmalov)"),
    "MS": (131, "Milliy sertifikat: namunaviy variantlar yechimi"),
}


def _tex_matn(t: str) -> str:
    """`\mavzusarlavha` argumentidagi oddiy TeX belgilarini matnga aylantiradi."""
    t = t.replace("``", "«").replace("''", "»").replace("---", "—").replace("--", "–")
    t = re.sub(r"(?<=[OoGg])'", "‘", t).replace("'", "’")
    t = " ".join(t.split())
    if re.search(r"[\{}$~^]", t):
        raise SystemExit(f"✗ sarlavhada TeX qoldi: {t}")
    return t


def _sarlavha(tex: Path) -> str:
    s = tex.read_text(encoding="utf-8")
    k = s.find("\mavzusarlavha")
    if k < 0:
        raise SystemExit(f"✗ \mavzusarlavha yo'q: {tex}")
    args, i, n, bosh = [], k, 0, 0
    while i < len(s) and len(args) < 2:
        if s[i] == "{":
            if n == 0:
                bosh = i + 1
            n += 1
        elif s[i] == "}":
            n -= 1
            if n == 0:
                args.append(s[bosh:i])
        i += 1
    return _tex_matn(args[1])


def tayyorla(qollanma: Path = QOLLANMA, paket: Path = MANBA) -> list[dict]:
    """Lokal qo'llanma papkalaridan server paketi: darslar.json + PDF lar."""
    paket.mkdir(parents=True, exist_ok=True)
    natija = []
    for kod in KITOBLAR:
        papka = qollanma / f"{kod}_sinf"
        for d in sorted(p for p in papka.iterdir() if p.is_dir() and p.name[:3].isdigit()):
            nnn = d.name[:3]
            pdf, tex = d / f"{nnn}.pdf", d / f"{nnn}.tex"
            if not (pdf.is_file() and tex.is_file()):
                raise SystemExit(f"✗ PDF/TeX yo'q: {d}")
            nom = _sarlavha(tex)
            if kod == "MS":                       # ikki variant — sarlavhalar bir xil
                nom = f"{'I' if int(nnn) <= 2 else 'II'} variant. {nom}"
            fayl = f"{kod}-{nnn}.pdf"
            shutil.copy2(pdf, paket / fayl)
            natija.append({"kitob": kod, "nnn": nnn, "nom": nom, "fayl": fayl})
    for i, d in enumerate(natija, 1):
        d["tartib"] = i
    (paket / "darslar.json").write_text(json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"paket: {len(natija)} dars -> {paket}")
    return natija


def darslar(manba: Path) -> list[dict]:
    royxat = json.loads((manba / "darslar.json").read_text(encoding="utf-8"))
    for d in royxat:
        d["pdf"] = manba / d["fayl"]
        if not d["pdf"].is_file():
            raise SystemExit(f"✗ PDF yo'q: {d['pdf']}")
    return royxat


def _zaxira(baza: Path, vaqt: str) -> Path:
    yol = baza.with_name(f"{baza.name}.geo_qollanma_{vaqt}.bak")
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
        shutil.copy2(indeks_yol, indeks_yol.with_name(f"qism_indeks.json.geo_{vaqt}.bak"))

    for d in royxat:
        kod = f"{PREFIKS}{d['kitob'].lower()}_{d['nnn']}"
        nom = d["nom"][:NOM_MAKS]
        sec_no, sec = KITOBLAR[d["kitob"]]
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

        fayl = f"mavzu-{tid}_geo{d['kitob'].lower()}-{d['nnn']}.pdf"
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
            baza.with_name(f"{baza.stem}.geo_qollanma_holat_{vaqt}.json").write_text(
                json.dumps(holat, ensure_ascii=False), encoding="utf-8")
    db.close()
    return stat


def orqaga(baza: Path, nazariya: Path) -> None:
    """Qaytarilmagan HAMMA yuklashni (yangisidan eskisiga) qaytaradi."""
    holatlar = sorted(h for h in baza.parent.glob(f"{baza.stem}.geo_qollanma_holat_*.json")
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
    p.add_argument("--baza")
    p.add_argument("--tayyorla", action="store_true", help="lokal: FANLAR dan server paketini qurish")
    p.add_argument("--manba", default=str(MANBA))
    p.add_argument("--nazariya", default=str(NAZARIYA))
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--orqaga", action="store_true")
    a = p.parse_args(argv)
    if a.tayyorla:
        tayyorla()
        return 0
    if not a.baza:
        p.error("--baza kerak")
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
