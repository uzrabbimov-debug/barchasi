# -*- coding: utf-8 -*-
"""Ikki ekspert kelishuvi — EXPERT1 vs EXPERT2.

MUHIM: kelishuv AGENT taklifi bilan emas, ikki INSON qarori
o'rtasida hisoblanadi. Agentni o'lchovga qo'shish natijani
buzardi — u yerda o'lchanayotgan narsa mapping qo'llanmasining
aniqligi, algoritmning aniqligi emas.

    section agreement    ikkalasi bir xil bo'limni tanladimi
    topic agreement      bir xil mavzu
    subtopic agreement   bir xil qismiy mavzu
    skill agreement      bir xil mahorat

Kelishmovchilik chiqsa, u AVTOMATIK «biri xato» degani emas.
Sabab tasnifi `Disagreement_Review` varag'ida — u yerda
EXPERT_ERROR eng oxirgi variant.

    venv/Scripts/python.exe tools/biologiya/kelishuv.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
QAROR = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"
IKKINCHI = FAN / "Biology_Second_Expert.xlsx"
CHIQISH = FAN / "06_ocr" / "_kelishuv.json"

TUGUN_ID = re.compile(r"\b(B\d{2}(?:\.M\d{2}(?:\.Q\d{2})?)?)\b")


def _id(v):
    if not v:
        return None
    m = TUGUN_ID.search(str(v))
    return m.group(1) if m else None


def _ekspert2() -> dict[str, dict]:
    if not IKKINCHI.exists():
        return {}
    from openpyxl import load_workbook
    ws = load_workbook(IKKINCHI, data_only=True)["Ikkinchi_ekspert"]
    b = {c.value: i for i, c in enumerate(ws[1])}
    natija = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[b["expert2_status"]]:
            continue
        qis = _id(r[b["expert2_subtopic"]])
        natija[r[b["question_id"]]] = {
            "subtopic": qis,
            "skill": r[b["expert2_skill"]],
            "status": r[b["expert2_status"]],
            "kim": r[b["reviewed_by"]],
        }
    return natija


def _ajdod(qis: str | None, taks: dict) -> tuple:
    """Qismiy mavzudan mavzu va bo'limni chiqaradi."""
    if not qis or qis not in taks:
        return None, None
    mav = taks[qis]["ota"]
    return taks[mav]["ota"], mav


def hisobla() -> dict:
    d = json.loads(QAROR.read_text(encoding="utf-8"))
    taks = {n["id"]: n for n in json.loads(
        (FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json")
        .read_text(encoding="utf-8"))["tugunlar"]}
    e1 = {q["question_id"]: q for q in d["qarorlar"]}
    e2 = _ekspert2()

    juftlar, farqlar = [], []
    for qid, ikki in sorted(e2.items()):
        bir = e1.get(qid)
        if not bir or not bir.get("expert_reviewed"):
            continue          # birinchi ekspert hali ko'rmagan
        b_bol, b_mav = _ajdod(bir.get("expert_subtopic_id"), taks)
        i_bol, i_mav = _ajdod(ikki["subtopic"], taks)
        juft = {
            "question_id": qid,
            "section": (b_bol, i_bol, b_bol == i_bol),
            "topic": (b_mav, i_mav, b_mav == i_mav),
            "subtopic": (bir.get("expert_subtopic_id"), ikki["subtopic"],
                         bir.get("expert_subtopic_id") == ikki["subtopic"]),
            "skill": (bir.get("expert_skill_id"), ikki["skill"],
                      bir.get("expert_skill_id") == ikki["skill"]),
            "status": (bir.get("expert_status"), ikki["status"]),
        }
        juftlar.append(juft)
        if not all(juft[k][2] for k in
                   ("section", "topic", "subtopic", "skill")):
            farqlar.append(juft)

    n = len(juftlar)
    kelishuv = {k: (sum(1 for j in juftlar if j[k][2]) / n if n else None)
                for k in ("section", "topic", "subtopic", "skill")}
    return {
        "usul": "EXPERT1 vs EXPERT2 (agent taklifi o'lchovga kirmaydi)",
        "namuna": len(e2),
        "taqqoslangan": n,
        "kelishuv": kelishuv,
        "sanoq": {k: sum(1 for j in juftlar if j[k][2])
                  for k in ("section", "topic", "subtopic", "skill")},
        "farqlar": farqlar,
        "izoh": ("Kelishmovchilik «biri xato» degani emas — sabab "
                 "Disagreement_Review varag'ida tasniflanadi."),
    }


def main() -> int:
    r = hisobla()
    CHIQISH.write_text(json.dumps(r, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}")
    print(f"   namuna {r['namuna']}, taqqoslangan {r['taqqoslangan']}")
    if not r["taqqoslangan"]:
        print("   Kelishuv HISOBLANMADI: ikki ekspert natijasi ham "
              "kerak (hozir yo'q). Bu kutilgan holat.")
        return 0
    for k, v in r["kelishuv"].items():
        print(f"   {k:10s} {v:6.1%}  "
              f"({r['sanoq'][k]}/{r['taqqoslangan']})")
    print(f"   farq: {len(r['farqlar'])} savol")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
