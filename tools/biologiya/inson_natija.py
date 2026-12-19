# -*- coding: utf-8 -*-
"""To'ldirilgan ekspert daftarini o'qib, holatlarni yangilaydi.

Bu skript `Biology_Human_Review.xlsx` dagi INSON kiritgan kataklarni
o'qiydi va `_ekspert_qarorlar.json` ga yozadi. Agent taklifini
o'chirmaydi: `agent_*` maydonlari joyida qoladi, ular ustiga
`expert_*` maydonlari qo'shiladi. Shu tufayli keyinchalik
AGENT_PROPOSED va EXPERT_FINAL ni taqqoslash mumkin.

QOIDA
`taxonomy_verified` faqat `expert_status ∈ {APPROVED, CHANGED}`
bo'lganda true bo'ladi. Boshqa hech qanday yo'l bilan emas.
Daftar bo'sh bo'lsa — hech narsa true bo'lmaydi va hisobot buni
ochiq yozadi.

    venv/Scripts/python.exe tools/biologiya/inson_natija.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
DAFTAR = FAN / "Biology_Human_Review.xlsx"
QAROR = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"

RUXSAT = {"APPROVED", "CHANGED"}
TUGUN_ID = re.compile(r"\b(B\d{2}(?:\.M\d{2}(?:\.Q\d{2})?)?)\b")


def _tugun_id(qiymat):
    """«B04.M02.Q02 — nom» ko'rinishidan ID ajratadi."""
    if not qiymat:
        return None
    m = TUGUN_ID.search(str(qiymat))
    return m.group(1) if m else None


def _oqi() -> dict[str, dict]:
    if not DAFTAR.exists():
        return {}
    from openpyxl import load_workbook
    wb = load_workbook(DAFTAR, data_only=True)

    natija: dict[str, dict] = {}
    ws = wb["Review_30"]
    bosh = {c.value: i for i, c in enumerate(ws[1])}
    for r in ws.iter_rows(min_row=2, values_only=True):
        qid = r[bosh["question_id"]]
        holat = r[bosh["expert_status"]]
        if not holat:
            continue
        natija[qid] = {
            "expert_section_id": _tugun_id(r[bosh["expert_section"]]),
            "expert_topic_id": _tugun_id(r[bosh["expert_topic"]]),
            "expert_subtopic_id": _tugun_id(r[bosh["expert_subtopic"]]),
            "expert_skill_id": r[bosh["expert_skill"]],
            "expert_status": holat,
            "expert_confidence": r[bosh["expert_confidence"]],
            "expert_name": r[bosh["expert_name"]],
            "reviewed_at": str(r[bosh["reviewed_at"]] or "") or None,
            "expert_note": r[bosh["expert_note"]],
            # Diagnostika pilot darvozasi uchun — bank shartidan alohida
            "diagnostic_skill_target": r[bosh["diagnostic_skill_target"]],
            "question_ambiguity_reviewed":
                r[bosh["question_ambiguity_reviewed"]],
        }

    # rasm ko'rigi
    if "Image_Review" in wb.sheetnames:
        ws = wb["Image_Review"]
        b = {c.value: i for i, c in enumerate(ws[1])}
        for r in ws.iter_rows(min_row=2, values_only=True):
            qid, natijasi = r[b["question_id"]], r[b["image_review_result"]]
            if natijasi:
                natija.setdefault(qid, {})["image_review_result"] = natijasi
    return natija


def birlashtir() -> tuple[list[dict], dict]:
    from tools.biologiya.audit import HUMAN_EXPERT, yoz
    d = json.loads(QAROR.read_text(encoding="utf-8"))
    taks = {n["id"]: n for n in
            json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]}
    inson = _oqi()
    ogoh: list[str] = []

    for q in d["qarorlar"]:
        e = inson.get(q["question_id"])
        if not e:
            continue
        # CHANGED bo'lsa tugun ID lari haqiqiy bo'lishi shart
        qis = e.get("expert_subtopic_id")
        if e.get("expert_status") == "CHANGED":
            if not qis:
                ogoh.append(f"{q['question_id']}: CHANGED, lekin "
                            f"expert_subtopic bo'sh")
            elif qis not in taks:
                ogoh.append(f"{q['question_id']}: taksonomiyada yo'q "
                            f"tugun {qis}")
        # Diagnostika pilot maydonlari — ro'yxatdan tashqari qiymat
        # jimgina qabul qilinmaydi. Noto'g'ri yozilgani darvozani
        # ochib yubormasin: qiymat tozalanadi va ogohlantirish qoladi.
        from bot.models_oquv import KOMPETENSIYA_NOMI
        maqsad = e.get("diagnostic_skill_target")
        if maqsad and maqsad not in KOMPETENSIYA_NOMI:
            ogoh.append(f"{q['question_id']}: kanonik modelda yo'q "
                        f"diagnostic_skill_target «{maqsad}» — tozalandi")
            e["diagnostic_skill_target"] = None
        nom = e.get("question_ambiguity_reviewed")
        if nom and nom not in ("OK", "AMBIGUOUS", "UNCERTAIN"):
            ogoh.append(f"{q['question_id']}: noma'lum "
                        f"question_ambiguity_reviewed «{nom}» — tozalandi")
            e["question_ambiguity_reviewed"] = None

        if e.get("expert_status") == "APPROVED" and not qis:
            # APPROVED — agent taklifi qabul qilindi
            e["expert_section_id"] = q["agent_section_id"]
            e["expert_topic_id"] = q["agent_topic_id"]
            e["expert_subtopic_id"] = q["agent_subtopic_id"]
            e["expert_skill_id"] = e.get("expert_skill_id") \
                or q["agent_skill_id"]
        # Har o'zgarish audit logga tushadi: kim, qachon, nimaga
        # asoslanib va oldingi qiymat nima edi.
        # §59 — imzo majburiy. Imzosiz APPROVED/CHANGED qabul
        # qilinmaydi: kim javobgarligi yozilmagan qaror kanonik
        # bo'la olmaydi, shuning uchun darvoza ochilmaydi.
        imzo = bool(e.get("expert_name")) and bool(e.get("reviewed_at"))
        if e.get("expert_status") in RUXSAT and not imzo:
            yoq = [a for a in ("expert_name", "reviewed_at") if not e.get(a)]
            ogoh.append(f"{q['question_id']}: {e['expert_status']}, lekin "
                        f"imzo to'liq emas ({', '.join(yoq)}) — "
                        f"qabul qilinmadi")
        kim = e.get("expert_name") or "NOMA'LUM_EKSPERT"
        sabab = e.get("expert_note") or f"human review: {e['expert_status']}"
        yangi_holat = {
            **e,
            "expert_reviewed": imzo,
            "taxonomy_verified": imzo and e.get("expert_status") in RUXSAT,
            # §11 — LOW ishonch ikkinchi ko'rikni majburiy qiladi
            "second_review_required": e.get("expert_confidence") == "LOW",
            "review_status": f"EXPERT_{e['expert_status']}",
        }
        for maydon, qiymat in yangi_holat.items():
            oldingi = q.get(maydon)
            if oldingi == qiymat:
                continue
            yoz(f"question:{q['question_id']}", maydon, oldingi, qiymat,
                HUMAN_EXPERT, kim, sabab)
        q.update(yangi_holat)

    d["inson_korigi_soni"] = sum(1 for q in d["qarorlar"]
                                 if q.get("expert_reviewed"))
    d["ogohlantirish"] = ogoh
    QAROR.write_text(json.dumps(d, ensure_ascii=False, indent=2),
                     encoding="utf-8")
    return d["qarorlar"], {"ogoh": ogoh}


def main() -> int:
    q, m = birlashtir()
    n = sum(1 for x in q if x.get("expert_reviewed"))
    print(f"Yozildi: {QAROR.relative_to(ILDIZ)}")
    print(f"   inson ko'rigidan o'tgan: {n} / {len(q)}")
    print(f"   taxonomy_verified: "
          f"{sum(1 for x in q if x['taxonomy_verified'])} / {len(q)}")
    print("   expert_status:",
          dict(Counter(x.get("expert_status") for x in q)))
    for o in m["ogoh"]:
        print("   OGOH:", o)
    if not n:
        print("\n   Daftar hali to'ldirilmagan — bu kutilgan holat, "
              "xato emas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
