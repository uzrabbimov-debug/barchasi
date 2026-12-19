# -*- coding: utf-8 -*-
"""Excel mavzusi → taksonomiya: avtomatik crosswalk ustidan EGA qarorlari (14.09.2026).

MANUAL_EXACT_ALIAS — ega ko'rib chiqib EXACT deb qabul qilgan NEAR_MATCH'lar.
TAQIQLANGAN        — hech qachon bog'lanmaydigan juftlar (regression bilan qo'riqlanadi).
YANGI_TUGUN        — production'da yo'q, alohida tugun kerak (birlashtirilmaydi).
                     Tugun production'ga yozilguncha savollar TAXONOMY_BLOCKED.
TITLE_FIX_PROPOSAL — production nomi kesik; avtomatik rename QILINMAYDI, faqat taklif.
"""
from __future__ import annotations

MANUAL_EXACT_ALIAS = {
    "6-025": {"topic_id": 364, "sabab": "Excel nomida imlo xatosi «Afiinada» → «Afinada demokratiya»"},
    "8-018": {"topic_id": 458, "sabab": "Production nomi kesik («…Movarounnahr va»), qamrov bir xil"},
    "9-017": {"topic_id": 509, "sabab": "«Tashqi siyosat» — Xiva xonligi bo'limidagi mavzu (508 dan keyin)"},
}
TAQIQLANGAN = {"9-017": {524}}
YANGI_TUGUN = {
    "8-005": {"code": "trd_8_004a", "parent_hint": "8-004 dan keyin, u bilan birlashtirilmaydi"},
    "10-1a": {"code": "trd_10_001a", "parent_hint": "10-001 dan keyin, 10-2 bilan birlashtirilmaydi"},
}
TITLE_FIX_PROPOSAL = {
    458: {"hozir": "Temuriylar davrida Movarounnahr va", "taklif": "Temuriylar davrida Movarounnahr va Xuroson",
          "avtomatik": False},
}


def kalit(sinf, excel_topic) -> str:
    t = str(excel_topic)
    return f"{sinf}-{t}"


def hal_qil(cw_qator: dict) -> dict:
    """crosswalk qatori → {mapping_status, topic_id, node_code, auto_import, sabab}."""
    k = kalit(cw_qator["sinf"], cw_qator["excel_mavzu_id"])
    if k in YANGI_TUGUN:
        return {"mapping_status": "NEW_TOPIC_NODE", "topic_id": None, "node_code": YANGI_TUGUN[k]["code"],
                "auto_import": False, "sabab": YANGI_TUGUN[k]["parent_hint"]}
    if k in MANUAL_EXACT_ALIAS:
        tid = MANUAL_EXACT_ALIAS[k]["topic_id"]
        assert tid not in TAQIQLANGAN.get(k, set()), (k, tid)
        return {"mapping_status": "MANUAL_EXACT_ALIAS", "topic_id": tid, "node_code": None, "auto_import": True,
                "sabab": MANUAL_EXACT_ALIAS[k]["sabab"]}
    if cw_qator["holat"] == "EXACT" and cw_qator["topic_id"] not in TAQIQLANGAN.get(k, set()):
        return {"mapping_status": "EXACT", "topic_id": cw_qator["topic_id"], "node_code": None, "auto_import": True,
                "sabab": ""}
    return {"mapping_status": cw_qator["holat"], "topic_id": None, "node_code": None, "auto_import": False,
            "sabab": "ega qarori yo'q"}
