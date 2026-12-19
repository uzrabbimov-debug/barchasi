# -*- coding: utf-8 -*-
"""Qamrov v4 — FAQAT inson ekspert tasdiqlagan mapping hisobga olinadi.

v3 dan farqi: v3 agent taklifini sanardi, v4 esa sanamaydi. Agent
taklifi alohida ustunda ko'rinadi, lekin qamrov raqamiga
qo'shilmaydi. Shu sababli daftar to'ldirilmaguncha barcha
`verified_question_count` = 0 bo'lishi TO'G'RI natija.

    venv/Scripts/python.exe tools/biologiya/qamrov_v4.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
SOZLAMA = Path(__file__).with_name("qamrov_sozlama.json")
CHIQISH = FAN / "Biology_Coverage_Gap_v4.xlsx"

RUXSAT = {"APPROVED", "CHANGED"}


def hisobla():
    import sys
    sys.path.insert(0, str(ILDIZ))
    from tools.biologiya.hisobot_v2 import qatorlar
    rows = qatorlar()

    tasdiq = [r for r in rows if r.get("expert_status") in RUXSAT]
    verified = Counter(r.get("expert_subtopic_id") or r["agent_subtopic_id"]
                       for r in tasdiq)
    bank = Counter((r.get("expert_subtopic_id") or r["agent_subtopic_id"])
                   for r in rows if r["bank_eligible"])
    mock = Counter((r.get("expert_subtopic_id") or r["agent_subtopic_id"])
                   for r in rows if r["mock_eligible"])
    pilot = Counter((r.get("expert_subtopic_id") or r["agent_subtopic_id"])
                    for r in rows if r["diagnostic_pilot_eligible"])
    diag = Counter((r.get("expert_subtopic_id") or r["agent_subtopic_id"])
                   for r in rows if r["diagnostic_eligible"])
    agent = Counter(r["agent_subtopic_id"] for r in rows)
    return rows, verified, bank, mock, pilot, diag, agent


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    taks = {n["id"]: n for n in
            json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]}
    sz = json.loads(SOZLAMA.read_text(encoding="utf-8"))
    rows, verified, bank, mock, pilot, diag, agent = hisobla()
    qismiylar = [n for n in taks.values() if n["daraja"] == "qismiy"]

    wb = Workbook()

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font = Font(bold=True, color="FFFFFF")
            k.fill = PatternFill("solid", fgColor="264478")
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(kengliklar, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "Coverage_v4"
    jadval(ws, ["subtopic_id", "topic_id", "section_id", "subtopic_nom",
                "verified_question_count", "bank_eligible_count",
                "mock_eligible_count", "diagnostic_pilot_eligible_count",
                "diagnostic_eligible_count",
                "agent_proposed_count (hisobga OLINMAYDI)",
                "theory_count", "textbook_page_count", "image_count",
                "holat", "izoh"],
           [15, 11, 10, 54, 23, 20, 19, 30, 25, 34, 12, 19, 11, 14, 60])
    ranglar = {"QIZIL": "FFC7CE", "SARIQ": "FFEB9C",
               "OCH_YASHIL": "C6EFCE", "YASHIL": "C6EFCE"}
    sanoq = Counter()
    for n in qismiylar:
        v = verified[n["id"]]
        if v <= sz["qizil_maks"]:
            holat = "QIZIL"
        elif v <= sz["sariq_maks"]:
            holat = "SARIQ"
        elif v <= sz["och_yashil_maks"]:
            holat = "OCH_YASHIL"
        else:
            holat = "YASHIL"
        sanoq[holat] += 1
        izoh = ""
        if not v and agent[n["id"]]:
            izoh = (f"{agent[n['id']]} ta agent taklifi bor, lekin inson "
                    f"ekspert tasdiqlamagan — qamrovga qo'shilmadi")
        elif not v:
            izoh = "tasdiqlangan savol yo'q"
        ws.append([n["id"], n["ota"], taks[n["ota"]]["ota"], n["nom"],
                   v, bank[n["id"]], mock[n["id"]], pilot[n["id"]],
                   diag[n["id"]], agent[n["id"]], 0, 0, 0, holat, izoh])
        ws.cell(ws.max_row, 14).fill = PatternFill(
            "solid", fgColor=ranglar[holat])

    ws2 = wb.create_sheet("Xulosa")
    jadval(ws2, ["ko'rsatkich", "son", "izoh"], [46, 10, 84])
    n_ins = sum(1 for r in rows if r.get("expert_reviewed"))
    for a, b, c in [
        ("coverage rows", len(qismiylar), "196 qismiy mavzu"),
        ("taxonomy nodes", len(taks), "235 = 9 + 30 + 196"),
        ("savol (nmt02)", len(rows), ""),
        ("inson ko'rigidan o'tgan savol", n_ins, "expert_reviewed = true"),
        ("taxonomy_verified savol",
         sum(1 for r in rows if r["taxonomy_verified"]),
         "faqat APPROVED yoki CHANGED"),
        ("bank_eligible savol", sum(1 for r in rows if r["bank_eligible"]),
         ""),
        ("mock_eligible savol", sum(1 for r in rows if r["mock_eligible"]),
         ""),
        ("diagnostic_pilot_eligible savol",
         sum(1 for r in rows if r["diagnostic_pilot_eligible"]),
         "sandbox / pilot / kalibratsiya namunasi uchun"),
        ("diagnostic_eligible savol",
         sum(1 for r in rows if r["diagnostic_eligible"]),
         "production diagnostika — empirik ko'rsatkich talab qiladi"),
        ("qamrovi bor qismiy mavzu (tasdiqlangan)", len(verified), ""),
        ("agent taklifi tegilgan qismiy mavzu", len(agent),
         "qamrov raqamiga KIRMAYDI"),
    ]:
        ws2.append([a, b, c])
    ws2.append([])
    for k, v in sanoq.items():
        ws2.append([f"holat: {k}", v, "196 qismiy mavzudan"])
    ws2.append([])
    for k, v in sz.items():
        ws2.append([f"sozlama: {k}", v, "qamrov_sozlama.json"])

    from tools.biologiya.hisobot_v2 import versiya_varaq
    versiya_varaq(wb, "BIO_COVERAGE_V4", "EXPERT_GATED",
                  "Faqat inson ekspert tasdiqlagan mapping sanaladi.")
    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    yol = qur()
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    rows, verified, bank, mock, pilot, diag, agent = hisobla()
    print(f"   tasdiqlangan savol {len(verified)} qismiy mavzuda; "
          f"agent taklifi {len(agent)} qismiy mavzuda")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
