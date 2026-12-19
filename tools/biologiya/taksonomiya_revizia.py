# -*- coding: utf-8 -*-
"""Ekspert TCR qarorini TAXONOMY_REVISION_V2 sifatida qo'llaydi.

`BIO_MS_TAXONOMY_V1.json` HECH QACHON o'zgartirilmaydi. Qaror
qabul qilinsa, yangi fayl yaratiladi:

    BIO_MS_TAXONOMY_V2.json          yangi holat
    BIO_MS_TAXONOMY_revisions.jsonl  o'zgarish tarixi (append-only)

Shu tufayli V1 ga tayangan hamma eski hisobot va mapping o'z
kuchida qoladi, taqqoslash imkoni yo'qolmaydi.

Skript o'zi qaror qabul qilmaydi: u `Biology_Human_Review.xlsx`
ning `TCR` varag'idagi `expert_decision` ustunini o'qiydi.

    ACCEPT_EXISTING  mavjud tugun yetarli  -> V2 yaratilmaydi
    CREATE_V2_NODE   yangi qismiy mavzu    -> V2 da yangi tugun
    REMAP            mavjud boshqa tugunga -> taksonomiya o'zgarmaydi
    REJECT           so'rov asossiz        -> V2 yaratilmaydi

    venv/Scripts/python.exe tools/biologiya/taksonomiya_revizia.py
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS_DIR = FAN / "05_taksonomiya"
V1 = TAKS_DIR / "BIO_MS_TAXONOMY_V1.json"
V2 = TAKS_DIR / "BIO_MS_TAXONOMY_V2.json"
TARIX = TAKS_DIR / "BIO_MS_TAXONOMY_revisions.jsonl"
DAFTAR = FAN / "Biology_Human_Review.xlsx"

QARORLAR = {"ACCEPT_EXISTING", "CREATE_V2_NODE", "REMAP", "REJECT"}


def _qarorlar() -> list[dict]:
    if not DAFTAR.exists():
        return []
    from openpyxl import load_workbook
    wb = load_workbook(DAFTAR, data_only=True)
    if "TCR" not in wb.sheetnames:
        return []
    ws = wb["TCR"]
    b = {c.value: i for i, c in enumerate(ws[1])}
    natija = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[b["expert_decision"]]:
            continue
        natija.append({
            "id": r[b["TCR_ID"]],
            "qaror": str(r[b["expert_decision"]]).strip().upper(),
            "nom": r[b["yangi_node_nomi"]],
            "ota": r[b["yangi_node_otasi"]],
            "remap": r[b["remap_target_node"]],
            "asos": r[b["asos"]],
            "kim": r[b["expert_name"]],
            "sana": str(r[b["reviewed_at"]] or "") or None,
        })
    return natija


def _yangi_id(tugunlar, ota: str) -> str:
    bor = [n["id"] for n in tugunlar if n["ota"] == ota]
    keyingi = len(bor) + 1
    return f"{ota}.Q{keyingi:02d}"


def qolla(qarorlar: list[dict]) -> dict | None:
    asos = json.loads(V2.read_text(encoding="utf-8")) if V2.exists() \
        else json.loads(V1.read_text(encoding="utf-8"))
    tugunlar = asos["tugunlar"]
    mavjud = {n["id"] for n in tugunlar}
    ozgarish = []

    for q in qarorlar:
        qaror = q["qaror"]
        if qaror not in QARORLAR:
            raise SystemExit(f"{q['id']}: noma'lum qaror «{qaror}». "
                             f"Ruxsat: {', '.join(sorted(QARORLAR))}")

        if qaror in ("ACCEPT_EXISTING", "REJECT"):
            ozgarish.append({
                "tcr": q["id"], "amal": "YOPILDI", "qaror": qaror,
                "izoh": ("mavjud tugun yetarli deb topildi"
                         if qaror == "ACCEPT_EXISTING"
                         else "so'rov rad etildi — bo'shliq yo'q"),
                "kim": q["kim"], "sana": q["sana"]})
            continue

        if qaror == "REMAP":
            # Savollar MAVJUD boshqa tugunga ko'chiriladi. Taksonomiya
            # o'zgarmaydi — shuning uchun V2 ham yaratilmaydi.
            nishon = q["remap"]
            if not nishon:
                raise SystemExit(f"{q['id']}: REMAP uchun "
                                 f"remap_target_node shart")
            if nishon not in mavjud:
                raise SystemExit(f"{q['id']}: mavjud bo'lmagan tugunga "
                                 f"REMAP — {nishon}")
            ozgarish.append({
                "tcr": q["id"], "amal": "REMAP", "qaror": qaror,
                "nishon": nishon, "asos": q["asos"],
                "izoh": "savollar mavjud tugunga ko'chiriladi; "
                        "taksonomiya o'zgarmaydi",
                "kim": q["kim"], "sana": q["sana"]})
            continue

        # CREATE_V2_NODE
        if not q["nom"] or not q["ota"]:
            raise SystemExit(f"{q['id']}: CREATE_V2_NODE uchun "
                             f"yangi_node_nomi va yangi_node_otasi shart")
        if q["ota"] not in mavjud:
            raise SystemExit(f"{q['id']}: ota tugun yo'q — {q['ota']}")
        yangi = _yangi_id(tugunlar, q["ota"])
        tugunlar.append({
            "id": yangi, "daraja": "qismiy", "ota": q["ota"],
            "nom": q["nom"],
            "manba": {"fayl": "EXPERT_DECISION", "bet": None,
                      "bolim": q["id"], "usul": "TAXONOMY_REVISION_V2"},
            "korib_chiqish": "EXPERT_ADDED",
        })
        mavjud.add(yangi)
        ozgarish.append({"tcr": q["id"], "amal": "QO'SHILDI",
                         "qaror": qaror, "tugun": yangi, "ota": q["ota"],
                         "nom": q["nom"], "asos": q["asos"],
                         "kim": q["kim"], "sana": q["sana"]})

    if not any(o["amal"] == "QO'SHILDI" for o in ozgarish):
        return {"ozgarish": ozgarish, "v2_yozildi": False}

    asos["versiya"] = "BIO_MS_TAXONOMY_V2"
    asos["asos_versiya"] = "BIO_MS_TAXONOMY_V1"
    asos["yaratilgan"] = datetime.now().isoformat(timespec="seconds")
    V2.write_text(json.dumps(asos, ensure_ascii=False, indent=2),
                  encoding="utf-8")
    with TARIX.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"vaqt": asos["yaratilgan"],
                            "versiya": "BIO_MS_TAXONOMY_V2",
                            "ozgarish": ozgarish},
                           ensure_ascii=False) + "\n")
    return {"ozgarish": ozgarish, "v2_yozildi": True}


def main() -> int:
    q = _qarorlar()
    if not q:
        print("TCR varag'ida qaror yo'q — V1 tegilmadi.")
        print(f"V1: {V1.relative_to(ILDIZ)} (o'zgarmagan)")
        return 0
    natija = qolla(q)
    for o in natija["ozgarish"]:
        print(f"   {o['tcr']}: {o['amal']} "
              f"{o.get('tugun', '')} {o.get('nom', '')}")
    print(f"V1 o'zgarmadi. V2 yozildi: {natija['v2_yozildi']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
