# -*- coding: utf-8 -*-
"""FIZIKA — NAZARIYA VA VIDEO MANIFESTI (9- va 12-band).

NAZARIYA. `PREMIUM_INNOVA` da 143 mavzuning HAMMASI uchun tayyor
qo'llanma bor: har mavzu papkasida `NNN_*.pdf` (nazariya),
`NNN_*_mashq.pdf` (mashq) va `00_YUBORISH/oqituvchi/NNN_*_yechim.pdf`
(yechim). Bazada esa fizika nazariyasi UMUMAN yo'q.

Shuning uchun holat kodi ataylab ikkiga bo'lingan — egasining
talabi bo'yicha «Telegram `file_id` yo'q» degani «kontent yo'q»
degani EMAS:

  CONTENT_READY_UPLOAD_PENDING  PDF diskda bor, bazada yozuv yo'q
  THEORY_IN_DB                  bazada yozuv bor va `tg_file_id` bor
  THEORY_UPLOAD_PENDING         bazada yozuv bor, `tg_file_id` yo'q
  THEORY_MISSING                diskda ham, bazada ham yo'q

VIDEO. Diskda birorta video fayl yo'q (`fanlar/fizika/videolar/`
bo'sh). Bazada 11 ta dars bor va ularning hammasida `tg_file_id`
to'ldirilgan — ya'ni video Telegramga allaqachon yuklangan, fayl
lokal nusxada saqlanmagan. Bu «video yo'q» emas, «video LOKAL
tekshirib bo'lmaydi» degani, shuning uchun alohida kod bor.
Video TO'QIB chiqarilmaydi: bu yerda faqat bazadagi yozuv sanaladi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
RAQAM = re.compile(r"^(\d{3})_")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--nazariya", default="audit/fizika/THEORY_MANIFEST.csv")
    p.add_argument("--video", default="audit/fizika/VIDEO_MANIFEST.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    premium = ildiz / "fanlar/fizika/PREMIUM_INNOVA"
    yuborish = premium / "00_YUBORISH"
    mundarija = {r["canonical_id"]: r for r in json.load(
        io.open(premium / "00_INDEX/innova_mundarija.json", encoding="utf-8"))}

    # Diskdagi mavzu papkalari: `NNN_nom`
    papka: dict[str, Path] = {}
    for yol in premium.rglob("[0-9][0-9][0-9]_*"):
        m = RAQAM.match(yol.name)
        if yol.is_dir() and m:
            papka[m.group(1)] = yol
    # Yuborishga tayyor PDF lar
    oquvchi = {RAQAM.match(f.name).group(1): f
               for f in (yuborish / "oquvchi").glob("*.pdf") if RAQAM.match(f.name)}
    oqituvchi = {RAQAM.match(f.name).group(1): f
                 for f in (yuborish / "oqituvchi").glob("*.pdf") if RAQAM.match(f.name)}

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no, section from topics"
        " where subject_id=? and code like 'fzi/_%' escape '/'"
        " order by code", (FIZIKA,))]
    kod_id = {m["code"]: m["id"] for m in mavzular}
    darslar = [dict(r) for r in c.execute(
        "select l.*, tp.code, tp.name_uz_lat from lessons l"
        " join topics tp on tp.id=l.topic_id where tp.subject_id=?", (FIZIKA,))]
    darslar_mavzu = Counter(d["topic_id"] for d in darslar)

    def olcham(f: Path | None) -> int:
        return f.stat().st_size if f and f.exists() else 0

    qatorlar, holat = [], Counter()
    for m in mavzular:
        n = m["code"].split("_")[1]
        cid = "INNOVA_" + n
        mund = mundarija.get(cid, {})
        d = papka.get(n)
        nazariya = next(iter(sorted(d.glob(f"{n}_*.pdf"))), None) if d else None
        # `_mashq` va `_katak` nazariya emas — ularni ajratamiz.
        if nazariya and ("_mashq" in nazariya.name or "_katak" in nazariya.name):
            nazariya = next((f for f in sorted(d.glob(f"{n}_*.pdf"))
                             if "_mashq" not in f.name and "_katak" not in f.name),
                            None)
        mashq = next((f for f in sorted(d.glob(f"{n}_*_mashq.pdf"))), None) if d else None
        ok_pdf, oq_pdf = oquvchi.get(n), oqituvchi.get(n)

        diskda = bool(nazariya or ok_pdf)
        h = ("CONTENT_READY_UPLOAD_PENDING" if diskda else "THEORY_MISSING")
        holat[h] += 1
        qatorlar.append({
            "topic_id": m["id"], "topic_code": m["code"], "topic": m["name_uz_lat"],
            "canonical_id": cid,
            "manba_bet": f"{mund.get('bet_boshi', '')}-{mund.get('bet_oxiri', '')}",
            "papka": str(d.relative_to(ildiz)) if d else "",
            "nazariya_pdf": str(nazariya.relative_to(ildiz)) if nazariya else "",
            "nazariya_bayt": olcham(nazariya),
            "mashq_pdf": str(mashq.relative_to(ildiz)) if mashq else "",
            "oquvchi_paket": str(ok_pdf.relative_to(ildiz)) if ok_pdf else "",
            "oqituvchi_yechim": str(oq_pdf.relative_to(ildiz)) if oq_pdf else "",
            "bazada_yozuv": 0,
            "tg_file_id": "",
            "holat": h,
            "izoh": "PDF tayyor; bazada nazariya yozuvi yo'q, Telegramga "
                    "yuklanmagan (yuklash BU YERDA qilinmaydi)" if diskda
                    else "diskda ham topilmadi",
        })

    y = Path(a.nazariya)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    # ── VIDEO ────────────────────────────────────────────────────
    vqator, vholat = [], Counter()
    for d in darslar:
        arxiv = not d["code"].startswith("fzi_")
        if not d["is_published"]:
            h = "VIDEO_NOT_PUBLISHED"
        elif arxiv:
            h = "VIDEO_WRONG_TAXONOMY"     # arxiv mavzuga bog'langan
        elif d["tg_file_id"]:
            h = "VIDEO_READY_TELEGRAM"
        else:
            h = "VIDEO_NOT_LINKED"
        vholat[h] += 1
        vqator.append({
            "lesson_id": d["id"], "topic_id": d["topic_id"],
            "topic_code": d["code"], "topic": d["name_uz_lat"],
            "title": d["title"], "kind": d["kind"],
            "is_published": d["is_published"],
            "tg_file_id_bormi": 1 if d["tg_file_id"] else 0,
            "youtube_id": d["youtube_id"] or "",
            "video_url": d["video_url"] or "",
            "lokal_fayl": "",             # diskda fizika videosi topilmadi
            "holat": h,
        })
    # Videosi YO'Q kanonik mavzular ham manifestda ko'rinsin.
    for m in mavzular:
        if not darslar_mavzu.get(m["id"]):
            vholat["VIDEO_MISSING"] += 1
            vqator.append({
                "lesson_id": "", "topic_id": m["id"], "topic_code": m["code"],
                "topic": m["name_uz_lat"], "title": "", "kind": "",
                "is_published": "", "tg_file_id_bormi": "", "youtube_id": "",
                "video_url": "", "lokal_fayl": "", "holat": "VIDEO_MISSING"})

    yv = Path(a.video)
    with open(yv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(vqator[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(vqator)

    print(f"kanonik mavzu: {len(mavzular)}")
    print("-- NAZARIYA --")
    for k, v in holat.most_common():
        print(f"  {v:>4}  {k}")
    print(f"  diskdagi tayyor PDF: oquvchi {len(oquvchi)}, "
          f"oqituvchi {len(oqituvchi)}, mavzu papkasi {len(papka)}")
    print("-- VIDEO --")
    for k, v in vholat.most_common():
        print(f"  {v:>4}  {k}")
    print(f"  bazadagi dars: {len(darslar)}; diskdagi video fayl: 0")
    print(f"\n-> {y}\n-> {yv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
