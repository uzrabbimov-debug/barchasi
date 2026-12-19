# -*- coding: utf-8 -*-
"""Inson ko'rigi bosqichining yakuniy hisoboti.

Hamma raqam HAQIQIY ma'lumotdan o'qiladi — qo'lda yozilmaydi.
Daftar bo'sh bo'lsa hisobot nollarni ko'rsatadi va sababini
yozadi; bu nosozlik emas.

    venv/Scripts/python.exe tools/biologiya/hisobot_inson.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biology_Human_Review_Report.md"
DAFTAR = FAN / "Biology_Human_Review.xlsx"

OCR_SAVOL = ["NMT02-Q07", "NMT02-Q15", "NMT02-Q16", "NMT02-Q17",
             "NMT02-Q18", "NMT02-Q29", "NMT02-Q30"]


def _ocr_holati() -> dict:
    """OCR_Verify_6sinf varag'idan tasdiqlangan bloklar."""
    if not DAFTAR.exists():
        return {"blok": 0, "tasdiq": 0, "savol": 0}
    from openpyxl import load_workbook
    wb = load_workbook(DAFTAR, data_only=True, read_only=True)
    if "OCR_Verify_6sinf" not in wb.sheetnames:
        return {"blok": 0, "tasdiq": 0, "savol": 0}
    ws = wb["OCR_Verify_6sinf"]
    satrlar = ws.iter_rows(min_row=1, values_only=True)
    bosh = {v: i for i, v in enumerate(next(satrlar))}
    blok = tasdiq = 0
    tugagan: dict[str, list[bool]] = {}
    for r in satrlar:
        blok += 1
        ok = bool(r[bosh["verified_text"]]) and \
            r[bosh["ocr_verdict"]] in ("VERIFIED", "CORRECTED")
        tasdiq += ok
        tugagan.setdefault(r[bosh["question_id"]], []).append(ok)
    wb.close()
    return {"blok": blok, "tasdiq": tasdiq,
            "savol": sum(1 for v in tugagan.values() if v and all(v))}


def _rasm_holati() -> dict:
    if not DAFTAR.exists():
        return {"jami": 0, "hal": 0, "natija": {}}
    from openpyxl import load_workbook
    wb = load_workbook(DAFTAR, data_only=True, read_only=True)
    ws = wb["Image_Review"]
    satrlar = ws.iter_rows(min_row=1, values_only=True)
    bosh = {v: i for i, v in enumerate(next(satrlar))}
    natija = []
    for r in satrlar:
        natija.append(r[bosh["image_review_result"]])
    wb.close()
    return {"jami": len(natija), "hal": sum(1 for x in natija if x),
            "natija": dict(Counter(x for x in natija if x))}


def _tcr_holati() -> dict:
    if not DAFTAR.exists():
        return {"jami": 0, "hal": 0, "qaror": {}}
    from openpyxl import load_workbook
    wb = load_workbook(DAFTAR, data_only=True, read_only=True)
    ws = wb["TCR"]
    satrlar = ws.iter_rows(min_row=1, values_only=True)
    bosh = {v: i for i, v in enumerate(next(satrlar))}
    q = [r[bosh["expert_decision"]] for r in satrlar]
    wb.close()
    return {"jami": len(q), "hal": sum(1 for x in q if x),
            "qaror": dict(Counter(x for x in q if x))}


def yig() -> dict:
    from tools.biologiya.hisobot_v2 import qatorlar
    from tools.biologiya.kelishuv import hisobla

    r = qatorlar()
    n = len(r)
    holat = Counter(x.get("expert_status") for x in r if x.get("expert_status"))
    ochiq = []

    korilgan = sum(1 for x in r if x["expert_reviewed"])
    # Agent aniqligi: FAQAT inson tasdiqlagan savollarda
    # o'lchanadi — tasdiqlanmagan savol javob kaliti emas.
    tasdiq = [x for x in r if x["taxonomy_verified"]]
    tv = len(tasdiq)
    tugri = sum(1 for x in tasdiq
                if x.get("agent_subtopic_id")
                == x.get("expert_subtopic_id"))
    if korilgan < n:
        ochiq.append(f"Review_30: {n - korilgan} savol ko'rilmagan")
    ocr = _ocr_holati()
    if ocr["savol"] < len(OCR_SAVOL):
        ochiq.append(f"OCR: {len(OCR_SAVOL) - ocr['savol']} savol "
                     f"tasdiqlanmagan ({ocr['blok'] - ocr['tasdiq']} blok)")
    rasm = _rasm_holati()
    if rasm["hal"] < rasm["jami"]:
        ochiq.append(f"Rasm ko'rigi: {rasm['jami'] - rasm['hal']} hal "
                     f"bo'lmagan")
    tcr = _tcr_holati()
    if tcr["hal"] < tcr["jami"]:
        ochiq.append(f"TCR: {tcr['jami'] - tcr['hal']} qaror kutilmoqda")
    kel = hisobla()
    if not kel["taqqoslangan"]:
        ochiq.append("Ikkinchi ekspert: 0 savol taqqoslangan")
    ikkinchi_korik = sum(1 for x in r if x.get("second_review_required"))
    if ikkinchi_korik:
        ochiq.append(f"SECOND_REVIEW_REQUIRED: {ikkinchi_korik} savol")

    return {
        "sana": date.today().isoformat(),
        "savol": n,
        "korilgan": korilgan,
        "holat": dict(holat),
        "taxonomy_verified": sum(1 for x in r if x["taxonomy_verified"]),
        "source_canonical": sum(1 for x in r
                                if x["source_verified_canonical"]),
        "ocr": ocr, "rasm": rasm, "tcr": tcr, "kelishuv": kel,
        "bank": sum(1 for x in r if x["bank_eligible"]),
        "mock": sum(1 for x in r if x["mock_eligible"]),
        "pilot": sum(1 for x in r if x["diagnostic_pilot_eligible"]),
        "diag": sum(1 for x in r if x["diagnostic_eligible"]),
        "stat": dict(Counter(x["statistics_status"] for x in r)),
        "ochiq": ochiq,
        # §26, §55 — taxminiy foiz yozilmaydi. Ikkalasi ham inson
        # kanonik mappingiga tayanadi; u yo'q ekan, o'lchov yo'q.
        "agreement": ("NOT_CALCULATED" if not kel["taqqoslangan"]
                      else f"{kel['kelishuv']['subtopic']:.0%} (subtopic)"),
        "agent_accuracy": ("NOT_CALCULATED" if not tv
                           else f"{tugri}/{tv}"),
    }


def _foiz(x, n):
    return f"{x}/{n}" + (f" ({x / n:.0%})" if n else "")


def yoz(d: dict) -> Path:
    n = d["savol"]
    k = d["kelishuv"]
    q = ["# Biologiya — inson ko'rigi bosqichi hisoboti", "",
         f"Sana: {d['sana']} · Taksonomiya: `BIO_MS_TAXONOMY_V1` "
         f"(muzlatilgan)", "",
         "Barcha raqam haqiqiy ma'lumotdan o'qildi "
         "(`hisobot_inson.py`), qo'lda yozilmadi.", "", "---", "",
         "## 1. Ko'rik holati", "",
         "| ko'rsatkich | son |", "|---|---|",
         f"| Human reviewed | **{_foiz(d['korilgan'], n)}** |"]
    for h in ("APPROVED", "CHANGED", "UNCERTAIN", "TAXONOMY_GAP",
              "SOURCE_REVIEW_REQUIRED"):
        q.append(f"| — {h} | {d['holat'].get(h, 0)} |")
    q += [f"| Taxonomy verified | **{_foiz(d['taxonomy_verified'], n)}** |",
          f"| Source canonical verified | {_foiz(d['source_canonical'], n)} |",
          f"| OCR verified | **{_foiz(d['ocr']['savol'], len(OCR_SAVOL))}** "
          f"savol · {_foiz(d['ocr']['tasdiq'], d['ocr']['blok'])} blok |",
          f"| Image review resolved | "
          f"**{_foiz(d['rasm']['hal'], d['rasm']['jami'])}** |",
          f"| TCR resolved | **{_foiz(d['tcr']['hal'], d['tcr']['jami'])}** |",
          f"| Second expert completed | "
          f"**{_foiz(k['taqqoslangan'], k['namuna'] or 10)}** |",
          f"| Agreement | **{d['agreement']}** |",
          f"| Agent accuracy | **{d['agent_accuracy']}** |",
          "", "## 2. Darvozalar", "",
          "| darvoza | son |", "|---|---|",
          f"| Bank eligible | **{_foiz(d['bank'], n)}** |",
          f"| Mock eligible | **{_foiz(d['mock'], n)}** |",
          f"| Diagnostic pilot eligible | **{_foiz(d['pilot'], n)}** |",
          f"| Diagnostic eligible | **{_foiz(d['diag'], n)}** |",
          "",
          "`statistics_status`: "
          + ", ".join(f"{a} — {b}" for a, b in d["stat"].items()),
          "",
          "`diagnostic_min_sample_n = null` bo'lgani uchun "
          "`diagnostic_eligible` chegara sozlanmaguncha `false` bo'lib "
          "qoladi. Pilot runtime yo'q — pilot ma'lumot yig'ilmaydi.",
          "", "## 3. Kelishuv (EXPERT1 vs EXPERT2)", ""]
    if not k["taqqoslangan"]:
        q += ["**NOT_CALCULATED** — ikki ekspert natijasi ham kerak.",
              "", "Agent taklifi bu o'lchovga KIRMAYDI: bu yerda "
              "mapping qo'llanmasining aniqligi o'lchanadi, "
              "algoritmniki emas.", ""]
    else:
        q += ["| daraja | kelishuv |", "|---|---|"]
        for a in ("section", "topic", "subtopic", "skill"):
            q.append(f"| {a} | {k['kelishuv'][a]:.0%} "
                     f"({k['sanoq'][a]}/{k['taqqoslangan']}) |")
        q += ["", f"Farqli savol: {len(k['farqlar'])}. Kelishmovchilik "
                  "«biri xato» degani emas — sabab "
                  "`Disagreement_Review` varag'ida tasniflanadi, "
                  "`EXPERT_ERROR` eng oxirgi variant.", ""]
    q += ["## 4. Ochiq masalalar", ""]
    q += [f"* {x}" for x in d["ochiq"]] or ["* yo'q"]
    q += ["", "## 5. Aktivatsiya bloki", "",
          "`biology.is_active = 0` · `topics(subject_id = 7) = 0` · "
          "production publish yo'q · full mock yo'q · adaptiv "
          "diagnostika yo'q.", ""]
    CHIQISH.write_text("\n".join(q) + "\n", encoding="utf-8")
    return CHIQISH


def main() -> int:
    d = yig()
    yol = yoz(d)
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    print(f"   human reviewed {d['korilgan']}/{d['savol']} · "
          f"OCR {d['ocr']['savol']}/{len(OCR_SAVOL)} · "
          f"rasm {d['rasm']['hal']}/{d['rasm']['jami']} · "
          f"TCR {d['tcr']['hal']}/{d['tcr']['jami']}")
    print(f"   bank {d['bank']} · mock {d['mock']} · "
          f"pilot {d['pilot']} · diag {d['diag']}")
    for x in d["ochiq"]:
        print("   OCHIQ:", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
