# -*- coding: utf-8 -*-
"""Ekspert uchun review navbati (xlsx): har savol — matn, variantlar, javob, manba, qiyinlik, tur, rasm, dublikat holati.

    python tools/qbank/tarix_uzzehn_expert_queue.py PAYLOAD.json DRAFTS_EXPORT.json OUT.xlsx

DRAFTS_EXPORT — production `history_uzzehn_drafts` dan [item_id, test_id, asset_id, workflow] ro'yxati.
Ekspert qarori ustuni: APPROVE / REJECT / EDIT_REQUIRED (ro'yxatdan tanlanadi). Fayl hech narsani nashr
qilmaydi; qarorlar keyin `history_uzzehn_drafts.expert_decision` ga alohida qadam bilan yoziladi.
Agent `expert_approved` ni hech qachon 1 qilmaydi.
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XlImage
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from PIL import Image

ILDIZ = Path(__file__).resolve().parents[2]
USTUNLAR = [("item_id", 16), ("batch_id", 22), ("test_id", 9), ("workflow", 17), ("savol", 48), ("A", 26), ("B", 26),
            ("C", 26), ("D", 26), ("to'g'ri javob", 8), ("tushuntirish", 40), ("manba hujjati", 26), ("bet", 6),
            ("manba parchasi", 50), ("qiyinlik", 9), ("savol turi", 18), ("vizual", 14), ("rasm", 30),
            ("dublikat holati", 22), ("dublikat qayta tekshiruvi", 30), ("bayroqlar", 18),
            ("EKSPERT QARORI", 16), ("ekspert izohi", 30)]


def main(payload_f: str, drafts_f: str, out: str) -> None:
    P = json.loads(Path(payload_f).read_text(encoding="utf-8"))
    D = {r[0]: r for r in json.loads(Path(drafts_f).read_text(encoding="utf-8"))}
    wb = Workbook()
    ws = wb.active
    ws.title = "review_queue"
    for i, (nom, eni) in enumerate(USTUNLAR, 1):
        c = ws.cell(1, i, nom)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="0B1F3A")
        ws.column_dimensions[c.column_letter].width = eni
    ws.freeze_panes = "B2"
    dv = DataValidation(type="list", formula1='"APPROVE,REJECT,EDIT_REQUIRED"', allow_blank=True)
    ws.add_data_validation(dv)
    qaror_ust = [n for n, _ in USTUNLAR].index("EKSPERT QARORI") + 1
    rasm_ust = [n for n, _ in USTUNLAR].index("rasm") + 1
    tartib = sorted(P["items"], key=lambda y: (not y["import"], y["batch_id"], y["item_id"]))
    for r, y in enumerate(tartib, 2):
        d = D.get(y["item_id"], [y["item_id"], None, None, y["workflow"]])
        opt = {o["id"]: o["text"] for o in y["options"]}
        dub = "; ".join(f"{x['tur']}#{x['test_id']}" for x in y.get("dedup_recheck") or [])
        qiymat = [y["item_id"], y["batch_id"], d[1], d[3], y["question_text"], opt.get("A"), opt.get("B"), opt.get("C"),
                  opt.get("D"), y["correct_option_id"], y["explanation"], y["source_document"], y["source_page"],
                  y["source_excerpt"], y["difficulty"], y["question_type"], y["visual_class"],
                  y.get("asset_path") or "", y["dedup_status"] + (" (ega qarori)" if y.get("owner_decision") else ""),
                  dub, ";".join(y["review_flags"]), None, None]
        for i, v in enumerate(qiymat, 1):
            ws.cell(r, i, v).alignment = Alignment(wrap_text=True, vertical="top")
        dv.add(ws.cell(r, qaror_ust))
        if y["workflow"] != "READY_FOR_EXPERT":
            for i in range(1, len(USTUNLAR) + 1):
                ws.cell(r, i).fill = PatternFill("solid", fgColor="FDECEA")
        ws.row_dimensions[r].height = 120
        if y.get("asset_path") and y["import"]:
            im = Image.open(ILDIZ / y["asset_path"]).convert("RGB")
            im.thumbnail((210, 150))
            b = io.BytesIO()
            im.save(b, "PNG")
            b.seek(0)
            xi = XlImage(b)
            ws.add_image(xi, ws.cell(r, rasm_ust).coordinate)
            ws.row_dimensions[r].height = max(120, im.height * 0.8)
    ws.auto_filter.ref = ws.dimensions
    izoh = wb.create_sheet("qoidalar")
    for i, t in enumerate([
        "Barcha savollar productionda is_published=0 — o'quvchiga ko'rinmaydi.",
        "EKSPERT QARORI: APPROVE / REJECT / EDIT_REQUIRED.",
        "APPROVE nashr qilish degani emas — nashr alohida siyosat va qadam bilan.",
        "Qizil qator (H11_T002_Q011): REVIEW_REQUIRED, SOURCE_CONFLICT (Burhonov / Burxonov) — import qilinmagan.",
        "Manba hujjati va parchasi faqat ekspert uchun; o'quvchiga ko'rsatilmaydi.",
    ], 1):
        izoh.cell(i, 1, t)
    izoh.column_dimensions["A"].width = 110
    wb.save(out)
    print(out, len(tartib))


if __name__ == "__main__":
    main(*sys.argv[1:4])
