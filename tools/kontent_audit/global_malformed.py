# -*- coding: utf-8 -*-
"""GLOBAL NOSOZ YOZUVLAR MANIFESTI (egasining 7-qarori).

`correct_option_id='='` + variant yo'q + `open_answer` bo'sh: savol
botda 0 ta tugma bilan chiqadi va javobini tekshirish imkoni yo'q.

Bu tarix bilan cheklanmaydi. Manifest UCHALA fanni sanaydi, lekin
TARIXDAN BOSHQA yozuvlar O'ZGARTIRILMAYDI — ular Fizika va
Matematika fazalari uchun BLOKER sifatida qayd etiladi.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FAN_NOMI = {1: "matematika", 4: "fizika", 5: "tarix"}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    qatorlar = [dict(r) for r in c.execute("""
        select tp.subject_id, t.id, t.topic_id, t.answer_kind, t.is_published,
               t.source, length(coalesce(t.open_answer,'')) kalit_uzunligi,
               length(coalesce(t.options,'[]')) variant_uzunligi
        from tests t join topics tp on tp.id = t.topic_id
        where t.correct_option_id = '=' order by tp.subject_id, t.id""")]

    # `answer_kind='ochiq'` savol umuman bormi — arxitektura holati.
    ochiq_tur = c.execute(
        "select count(*) from tests where answer_kind='ochiq'").fetchone()[0]

    fanlar: dict[str, dict] = {}
    for r in qatorlar:
        fan = FAN_NOMI.get(r["subject_id"], f"fan_{r['subject_id']}")
        d = fanlar.setdefault(fan, {
            "subject_id": r["subject_id"], "jami": 0, "nashrda": 0,
            "kaliti_bor": 0, "varianti_bor": 0, "mcq_deb_belgilangan": 0,
            "idlar": []})
        d["jami"] += 1
        d["nashrda"] += 1 if r["is_published"] else 0
        d["kaliti_bor"] += 1 if r["kalit_uzunligi"] else 0
        d["varianti_bor"] += 1 if r["variant_uzunligi"] > 2 else 0
        d["mcq_deb_belgilangan"] += 1 if r["answer_kind"] == "mcq" else 0
        d["idlar"].append(r["id"])

    manifest = {
        "nima": "correct_option_id='=' bo'lgan, lekin variantsiz va kalitsiz savollar",
        "oqibati": "botda 0 ta variant tugmasi; javob tekshirilmaydi",
        "arxitektura": {
            "answer_kind_ochiq_savol_soni": ochiq_tur,
            "izoh": "bazada `answer_kind='ochiq'` savol UMUMAN yo'q — ya'ni "
                    "ochiq javobli topshiriq uchun kanonik yo'l amalda "
                    "ishlatilmayapti",
        },
        "fanlar": fanlar,
        "jami": sum(d["jami"] for d in fanlar.values()),
        "qaror": "Tarixdan boshqa yozuvlar bu fazada O'ZGARTIRILMAYDI; "
                 "Fizika va Matematika fazalari uchun BLOKER",
    }
    Path(a.chiqish).parent.mkdir(parents=True, exist_ok=True)
    Path(a.chiqish).write_text(json.dumps(manifest, ensure_ascii=False, indent=1),
                               encoding="utf-8")

    print(f"jami nosoz: {manifest['jami']}")
    print(f"`answer_kind='ochiq'` savol bazada: {ochiq_tur}")
    print(f"\n{'fan':<14}{'jami':>7}{'nashrda':>9}{'kaliti bor':>12}"
          f"{'varianti bor':>14}{'mcq belgili':>13}")
    for fan, d in sorted(fanlar.items(), key=lambda kv: -kv[1]["jami"]):
        print(f"{fan:<14}{d['jami']:>7}{d['nashrda']:>9}{d['kaliti_bor']:>12}"
              f"{d['varianti_bor']:>14}{d['mcq_deb_belgilangan']:>13}")
    print(f"\n-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
