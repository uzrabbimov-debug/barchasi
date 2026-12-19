# -*- coding: utf-8 -*-
"""NAZARIYA YUKLASH MANIFESTI — diskdagi nazariyani bazaga tayyorlash.

Eng muhim farq, 7-band bo'yicha: **Telegram `file_id` yo'qligi
«kontent yo'q» degani EMAS.** Fayl diskda turibdi, mavzuga bog'lanadi,
faqat botga yuklanmagan. Shuning uchun uch holat ajratiladi:

    CONTENT_READY_UPLOAD_PENDING  fayl bor, mavzu aniq, faqat yuklash qoldi
    MAPPING_REVIEW_REQUIRED       fayl bor, lekin qaysi mavzu ekani noaniq
    CONTENT_MISSING               fayl umuman yo'q

Mavzu bog'lanishi DETERMINISTIK qoida bilan: `section_no` (sinf + kitob)
va mavzu TARTIBI bo'yicha, ustiga nom ustma-ustligi tekshiriladi.
Ikkalasi ham mos kelsa `CONTENT_READY_UPLOAD_PENDING`, aks holda
`MAPPING_REVIEW_REQUIRED`. Nomi bo'yicha TAXMIN qilinmaydi.

`telegram_file_id` ustuni ataylab bo'sh: uni to'ldirish uchun haqiqiy
botga yuklash kerak, bu lokal chegaradan tashqarida (8-band).
"""
from __future__ import annotations

import argparse
import csv
import io
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TARIX = 5

HOLATLAR = ("CONTENT_READY_UPLOAD_PENDING", "MAPPING_REVIEW_REQUIRED",
            "CONTENT_MISSING")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nazariya", default="audit/tarix/THEORY_INVENTORY.csv")
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--csv", default="audit/tarix/THEORY_UPLOAD_MANIFEST.csv")
    a = p.parse_args(argv)

    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row
    mavzular = {r["id"]: dict(r) for r in ish.execute(
        'select id, code, name_uz_lat nom, section_no, "order" tartib'
        " from topics where subject_id=?", (TARIX,))}

    # Bazada allaqachon darsi bor mavzular.
    bazada = defaultdict(int)
    for r in ish.execute(
            "select l.topic_id, count(*) n from lessons l join topics t"
            " on t.id=l.topic_id where t.subject_id=? group by 1", (TARIX,)):
        bazada[r["topic_id"]] = r["n"]

    # Diskdagi nazariya fayllari mavzu bo'yicha.
    fayllar = defaultdict(list)
    bogsiz = 0
    for q in csv.DictReader(io.open(a.nazariya, encoding="utf-8-sig"),
                            delimiter=";"):
        tid = q.get("existing_topic_id")
        if not tid:
            bogsiz += 1
            continue
        fayllar[int(tid)].append(q)

    qatorlar = []
    for tid, m in sorted(mavzular.items(),
                         key=lambda kv: (kv[1]["section_no"] or 0,
                                         kv[1]["tartib"])):
        fayl = fayllar.get(tid, [])
        det = [q for q in fayl if q.get("deterministic_link") == "HA"]
        if not fayl:
            holat = "CONTENT_MISSING"
        elif det:
            holat = "CONTENT_READY_UPLOAD_PENDING"
        else:
            holat = "MAPPING_REVIEW_REQUIRED"

        # Betlar manba yo'lidagi bob tartibidan olinadi; ular allaqachon
        # tartiblangan, shuning uchun qayta tartiblanmaydi.
        namuna = det or fayl
        pdf = [q for q in namuna if q.get("format") == ".pdf"]
        rasm = [q for q in namuna if q.get("format") in (".png", ".jpg", ".jpeg")]

        qatorlar.append({
            "topic_id": tid,
            "topic_code": m["code"],
            "topic_name": m["nom"],
            "class_section_no": m["section_no"] or "",
            "topic_order": m["tartib"],
            "theory_in_db": bazada.get(tid, 0),
            "source_files_total": len(fayl),
            "source_files_deterministic": len(det),
            "source_file": namuna[0]["source_file"] if namuna else "",
            "source_order": namuna[0].get("chapter_order", "") if namuna else "",
            "pdf_count": len(pdf),
            "image_count": len(rasm),
            "media_files": " | ".join(q["source_file"] for q in namuna[:8]),
            "sha256_first": namuna[0].get("sha256", "") if namuna else "",
            "mapping_evidence": (
                "section_no + tartib MOS, nom ustma-ustligi ham MOS"
                if det else
                "section_no + tartib bo'yicha topildi, NOM MOS KELMADI"
                if fayl else ""),
            "telegram_file_id": "",          # 8-band: lokal olinmaydi
            "local_available": "HA" if fayl else "YO'Q",
            "mini_app_available": "HA" if fayl else "YO'Q",
            "status": holat,
        })

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    sanoq = Counter(q["status"] for q in qatorlar)
    print("=== NAZARIYA HOLATI (390 mavzu) ===")
    for h in HOLATLAR:
        print(f"  {sanoq.get(h, 0):>4}  {h}")
    print(f"\n  bazada darsi bor      : {sum(1 for q in qatorlar if q['theory_in_db'])}")
    print(f"  yuklashga tayyor fayl : "
          f"{sum(q['source_files_deterministic'] for q in qatorlar)}")
    print(f"  mavzuga bog'lanmagan fayl (inventarda): {bogsiz}")
    print(f"\n-> {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
