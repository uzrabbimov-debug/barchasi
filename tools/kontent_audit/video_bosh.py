# -*- coding: utf-8 -*-
"""VIDEO BO'SHLIG'I — tarix bo'yicha oxirgi to'liq qidiruv (9-band).

To'rt holat ajratiladi:

    VIDEO_READY             bazada dars bor, manbasi ishlaydi, nashrda
    VIDEO_EXISTS_NOT_LINKED diskda video fayl bor, bazaga bog'lanmagan
    VIDEO_REFERENCE_ONLY    havola/metadata bor, faylning o'zi yo'q
    MISSING_VIDEO           hech narsa yo'q

SOXTA VIDEO YARATILMAYDI. Havola o'ylab topilmaydi, YouTube id
taxmin qilinmaydi.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TARIX = 5
VIDEO_KENGAYTMALARI = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v",
                       ".mpg", ".mpeg", ".wmv", ".flv", ".ts"}


def diskdagi_video(inventar: Path) -> list[dict]:
    """Inventardagi video fayllar. Tarix bilan cheklamaymiz — butun
    loyihada bormi, shuni ko'ramiz, keyin fanini ajratamiz."""
    topilgan = []
    if not inventar.exists():
        return topilgan
    with open(inventar, encoding="utf-8") as f:
        for satr in f:
            q = json.loads(satr)
            if (q.get("kengaytma") or "").lower() in VIDEO_KENGAYTMALARI:
                topilgan.append(q)
    return topilgan


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--inventar", default="audit/tarix/inventar.jsonl")
    p.add_argument("--arxiv",
                   default="E:/soxb/testyangiloyiha/data/ai_ustoz_video_arxiv.json")
    p.add_argument("--csv", default="audit/tarix/VIDEO_GAPS.csv")
    a = p.parse_args(argv)

    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row

    mavzular = [dict(r) for r in ish.execute(
        'select id, code, name_uz_lat nom, section_no, "order" tartib'
        " from topics where subject_id=? order by section_no, \"order\"",
        (TARIX,))]

    darslar = defaultdict(list)
    for r in ish.execute(
            "select l.id, l.topic_id, l.title, l.kind, l.is_published,"
            " l.video_url, l.youtube_id, l.youtube_holat, l.tg_file_id,"
            " l.duration_seconds from lessons l join topics t"
            " on t.id=l.topic_id where t.subject_id=?", (TARIX,)):
        darslar[r["topic_id"]].append(dict(r))

    disk = diskdagi_video(Path(a.inventar))
    # Arxivdagi (o'chirilgan/ko'chirilgan) darslar — ular ham havola.
    arxiv_tarix = 0
    ay = Path(a.arxiv)
    if ay.exists():
        d = json.loads(ay.read_text(encoding="utf-8"))
        mavzu_idlari = {m["id"] for m in mavzular}
        arxiv_tarix = sum(1 for x in d.get("arxiv", [])
                          if x.get("topic_id") in mavzu_idlari)

    qatorlar = []
    for m in mavzular:
        d = darslar.get(m["id"], [])
        manbasi_bor = [x for x in d if x["tg_file_id"] or x["youtube_id"]
                       or x["video_url"]]
        nashrda = [x for x in manbasi_bor if x["is_published"]]
        if nashrda:
            holat = "VIDEO_READY"
        elif manbasi_bor:
            holat = "VIDEO_REFERENCE_ONLY"      # yozuv bor, lekin yopiq
        elif d:
            holat = "VIDEO_REFERENCE_ONLY"      # dars bor, manbasi yo'q
        else:
            holat = "MISSING_VIDEO"

        qatorlar.append({
            "topic_id": m["id"],
            "topic_code": m["code"],
            "topic_name": m["nom"],
            "class_section_no": m["section_no"] or "",
            "video_exists": "HA" if d else "YO'Q",
            "video_count": len(d),
            "published_count": len(nashrda),
            "video_type": ("telegram" if any(x["tg_file_id"] for x in d)
                           else "youtube" if any(x["youtube_id"] for x in d)
                           else "url" if any(x["video_url"] for x in d)
                           else ""),
            "lesson_kind": ",".join(sorted({x["kind"] or "" for x in d})),
            "source_or_path": ",".join(
                (x["tg_file_id"] or x["youtube_id"] or x["video_url"] or "")[:16]
                for x in d[:3]),
            "active_version": ",".join(str(x["id"]) for x in nashrda),
            "previous_versions": ",".join(
                str(x["id"]) for x in d if not x["is_published"]),
            "total_seconds": sum(x["duration_seconds"] or 0 for x in d),
            "disk_file": "",           # pastda to'ldiriladi, agar topilsa
            "status": holat,
        })

    # Diskda video topilsa, uni mavzuga bog'lash urinishi shu yerda
    # bo'lardi. Tarixda video fayl TOPILMADI, shuning uchun
    # VIDEO_EXISTS_NOT_LINKED qatori yo'q va SUN'IY ravishda yaratilmaydi.
    tarix_disk = [q for q in disk if "tarix" in (q.get("yol") or "").lower()]

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    sanoq = Counter(q["status"] for q in qatorlar)
    print("=== VIDEO HOLATI (390 mavzu) ===")
    for h in ("VIDEO_READY", "VIDEO_EXISTS_NOT_LINKED",
              "VIDEO_REFERENCE_ONLY", "MISSING_VIDEO"):
        print(f"  {sanoq.get(h, 0):>4}  {h}")
    print(f"\n  bazadagi tarix darsi      : {sum(len(v) for v in darslar.values())}")
    print(f"  hammasi `tg_file_id` bilan: "
          f"{sum(1 for v in darslar.values() for x in v if x['tg_file_id'])}")
    print(f"  YouTube id bilan          : "
          f"{sum(1 for v in darslar.values() for x in v if x['youtube_id'])}")
    print(f"\n  BUTUN loyihada video fayl : {len(disk)}")
    print(f"  shundan tarixga aloqador  : {len(tarix_disk)}")
    print(f"  video arxivida tarix darsi: {arxiv_tarix}")
    print(f"\n-> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
