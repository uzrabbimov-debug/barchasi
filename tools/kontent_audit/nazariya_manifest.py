# -*- coding: utf-8 -*-
"""NAZARIYA MANIFESTI (egasining 10-qarori) — AVTOMATIK IMPORT YO'Q.

7 000 dan ortiq qo'llanma beti bazaga ko'chirilmaydi. Avval manifest:
qaysi fayl, qaysi sinf, qaysi kitob, qaysi mavzu nomzodi, mavjud
mavzu bog'lanishi bor-yo'qligi, media va dublikat xeshi.

Yo'l tuzilishidan o'qiladi (deterministik, taxminsiz):

    fanlar/tarix/PREMIUM_QOLLANMA/09_sinf/J_Jahon_tarixi/
        010_rossiya-buyuk-knyazlikdan-imperiya-sari/010.pdf
        ^sinf          ^kitob                ^tartib + slug

Mavzu bog'lanishi DETERMINISTIK qoida bilan izlanadi:
`section_no` (sinf + kitob kodi) va mavzu TARTIBI bo'yicha. Nomlar
bo'yicha taxmin qilinmaydi — u topilsa `nom_mos` ustuni `HA` bo'ladi,
aks holda `TEKSHIRILSIN`.

AI nazariya TO'QIMAYDI: bu skript faqat mavjud faylni sanaydi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# fanlar/tarix/PREMIUM_QOLLANMA/09_sinf/J_Jahon_tarixi/010_slug/010.pdf
QOLLANMA = re.compile(
    r"^fanlar/tarix/PREMIUM_QOLLANMA/(?P<sinf>\d{2})_sinf/"
    r"(?P<kitob>[A-Z])_(?P<kitob_nomi>[^/]+)/"
    r"(?P<tartib>\d{3})_(?P<slug>[^/]+)/(?P<fayl>.+)$")
# fanlar/tarix/telegram/09_sinf/09J_010_Nom.pdf
TELEGRAM = re.compile(
    r"^fanlar/tarix/telegram/(?P<sinf>\d{2})_sinf/"
    r"(?P<sinf2>\d{2})(?P<kitob>[A-Z])_(?P<tartib>\d{3})_(?P<slug>.+)\.pdf$")
# mavzularboyicha/tarix/maktab darsliklari/9-sinf 9-Sinf Jahon tarixi.pdf
DARSLIK = re.compile(
    r"^mavzularboyicha/tarix/(?P<papka>maktab darsliklari|yangikitob)/(?P<fayl>.+)$")

# Kitob harfi -> `section_no` ikkinchi raqami.
# O — O'zbekiston tarixi (1), J — Jahon tarixi (2).
KITOB_KODI = {"O": 1, "J": 2}


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc'`]", "'", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def slug_matni(slug: str) -> str:
    return normalize(slug.replace("-", " ").replace("_", " "))


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--inventar", required=True)
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--csv", required=True)
    p.add_argument("--json", default=None)
    a = p.parse_args(argv)

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat nom, section_no, \"order\" tartib"
        " from topics where subject_id=5")]
    # (section_no, tartib) -> mavzu; darslik daraxti aynan shunday kodlangan.
    bolim_tartib = {}
    for m in mavzular:
        if m["section_no"]:
            bolim_tartib.setdefault((int(m["section_no"]), int(m["tartib"])), m)
    nom_bilan = defaultdict(list)
    for m in mavzular:
        nom_bilan[normalize(m["nom"])].append(m)

    darsi_bor = {r[0] for r in c.execute(
        """select distinct l.topic_id from lessons l
           join topics tp on tp.id=l.topic_id where tp.subject_id=5""")}

    qatorlar = []
    xesh_guruh = defaultdict(list)
    for l in io.open(a.inventar, encoding="utf-8"):
        q = json.loads(l)
        yol = q["yol"]
        m = QOLLANMA.match(yol) or TELEGRAM.match(yol)
        d = DARSLIK.match(yol)
        if not (m or d):
            continue
        if q.get("kengaytma") not in (".pdf", ".png", ".jpg", ".jpeg", ".txt",
                                      ".tex", ".docx", ".doc"):
            continue

        if m:
            g = m.groupdict()
            sinf = int(g["sinf"])
            kitob = g.get("kitob") or ""
            tartib = int(g["tartib"])
            slug = g["slug"]
            manba_turi = ("qollanma" if "PREMIUM_QOLLANMA" in yol
                          else "qollanma_telegram_nusxasi")
            section_no = (sinf * 10 + KITOB_KODI.get(kitob, 1)
                          if sinf >= 7 else sinf * 10 + 1)
            nomzod = bolim_tartib.get((section_no, tartib))
            nom_mos = "TEKSHIRILSIN"
            if nomzod:
                ust = set(slug_matni(slug).split()) & set(normalize(nomzod["nom"]).split())
                nom_mos = "HA" if len(ust) >= 2 else "TEKSHIRILSIN"
        else:
            sinf = None
            g2 = re.match(r"(\d{1,2})-sinf", d.group("fayl"))
            if g2:
                sinf = int(g2.group(1))
            kitob = ("J" if "Jahon" in d.group("fayl") else
                     "O" if "zbekiston" in d.group("fayl") else "")
            tartib = None
            slug = d.group("fayl")
            manba_turi = ("darslik" if d.group("papka") == "maktab darsliklari"
                          else "darslik_yangi_2025")
            section_no = None
            nomzod = None
            nom_mos = "TEKSHIRILSIN"

        qator = {
            "source_file": yol,
            "format": q.get("kengaytma"),
            "size_bytes": q.get("hajm"),
            "sha256": (q.get("sha256") or "")[:32],
            "source_type": manba_turi,
            "subject": "tarix",
            "class": sinf or "",
            "book": {"O": "O'zbekiston tarixi", "J": "Jahon tarixi"}.get(kitob, ""),
            "chapter_order": tartib if tartib is not None else "",
            "topic_candidate_slug": slug[:90],
            "section_no": section_no or "",
            "existing_topic_id": nomzod["id"] if nomzod else "",
            "existing_topic_name": nomzod["nom"] if nomzod else "",
            "name_match": nom_mos,
            "topic_already_has_lesson": ("HA" if nomzod and nomzod["id"] in darsi_bor
                                         else "YO'Q" if nomzod else ""),
            "media_available": "HA" if q.get("hajm") else "YO'Q (bo'sh fayl)",
            "deterministic_link": ("HA" if nomzod and nom_mos == "HA" else "YO'Q"),
        }
        qatorlar.append(qator)
        if q.get("sha256"):
            xesh_guruh[q["sha256"]].append(yol)

    yol_csv = Path(a.csv)
    yol_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(yol_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    dubl = {h: v for h, v in xesh_guruh.items() if len(v) > 1}
    det = sum(1 for q in qatorlar if q["deterministic_link"] == "HA")
    print(f"nazariya fayli: {len(qatorlar)}")
    print(f"deterministik bog'lanadigan: {det}")
    print(f"dublikat guruhi: {len(dubl)} (ortiqcha {sum(len(v) - 1 for v in dubl.values())})")
    print("\n-- manba turi --")
    for k, v in Counter(q["source_type"] for q in qatorlar).most_common():
        print(f"{v:>6}  {k}")
    print("\n-- sinf --")
    for k, v in sorted(Counter(q["class"] for q in qatorlar).items(),
                       key=lambda kv: str(kv[0])):
        print("  {}: {}".format(k or "(sinf yozilmagan)", v))
    print("\n-- mavzu bog'lanishi --")
    for k, v in Counter(q["deterministic_link"] for q in qatorlar).most_common():
        print(f"{v:>6}  deterministik={k}")
    print(f"\n-> {yol_csv}")

    if a.json:
        Path(a.json).write_text(json.dumps({
            "fayl_soni": len(qatorlar),
            "deterministik_boglanadigan": det,
            "dublikat_guruhi": len(dubl),
            "manba_turi": dict(Counter(q["source_type"] for q in qatorlar)),
            "import_qilinmadi": True,
            "izoh": "Egasining 10-qarori: avtomatik import YO'Q, avval manifest",
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"-> {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
