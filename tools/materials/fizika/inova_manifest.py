"""MANIFEST va PUBLISH GATE — mavzuning provenansi va chiqarish huquqi.

`PUBLISH_ELIGIBLE` — texnik imkon, `PUBLISHED` emas. Nashr qarori
har doim insonники: `auto_publish` doimo `false` (43-band).

Ishlatish:  python tools/materials/fizika/inova_manifest.py 10
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_chizma_qa as chizma_qa  # noqa: E402
import inova_formula as formula  # noqa: E402
import inova_nazariya_qa as nazariya_qa  # noqa: E402
import inova_oqish as oqish  # noqa: E402
import inova_qa as qa  # noqa: E402
import inova_workbook as workbook  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"

# Generator va QA versiyalari: qoida o'zgarganda oshiriladi, shunda
# eski manifestdagi natija qaysi qoida bilan olingani ko'rinadi.
GENERATOR_VERSION = "2026.09.10"
QA_VERSION = "2026.09.10"
# Nazariya shu holatga yetmaguncha mavzu nashrga yaroqli emas.
TASDIQ_HOLATLARI = {"THEORY_APPROVED", "WORKBOOK_READY"}


def yigib_ol(raqam: int) -> dict:
    """Bitta mavzu uchun manifest satrini yig'adi."""
    asl = json.loads(
        (FIZIKA / "asl" / f"{raqam:03d}" / "asl.json").read_text(encoding="utf-8"))
    pdf = FIZIKA / "workbook" / f"{raqam:03d}" / f"{raqam:03d}_workbook.pdf"

    ish_qa = qa.tekshir(raqam)
    chizma = chizma_qa.matritsa(raqam)
    nazariya_fayl = FIZIKA / "nazariya" / f"{raqam:03d}.json"
    naz = (json.loads(nazariya_fayl.read_text(encoding="utf-8"))
           if nazariya_fayl.exists() else {})
    naz_qa = nazariya_qa.tekshir(raqam) if naz else {}

    manbada = [q for q in chizma if q["source_has_diagram"]]
    baholar = oqish.baho(raqam)
    qayta = 0
    for s_raqam, tartib in [(b["savol"],
                            int(b["fayl"].rsplit("_", 1)[-1].split(".")[0]))
                           for b in baholar]:
        if workbook.qayta_chizilgan(raqam, s_raqam, tartib):
            qayta += 1
    yumshoq = len([b for b in baholar if b["qaror"] == "SOURCE_SOFT"])
    oqilmas = len([b for b in baholar if b["qaror"] == "SOURCE_UNREADABLE"])
    ochiq = [t for t in naz.get("review", []) if t.get("status") == "OCHIQ"]
    fizik_ochiq = [t for t in ochiq
                   if t.get("type") in ("PHYSICS_FIX", "SOURCE_SCOPE_ISSUE",
                                        "LEAKAGE_RISK")]
    til_ochiq = [t for t in ochiq if t.get("type") == "LANGUAGE_FIX"]

    manifest = {
        "topic_id": raqam,
        "topic_name": asl["mavzu"],
        "generator_version": GENERATOR_VERSION,
        "qa_version": QA_VERSION,
        "source_pages": asl["betlar"],
        "question_count": asl["savollar_soni"],
        "page_count": fitz.open(pdf).page_count if pdf.exists() else 0,
        "diagram_count": sum(len(s.get("rasmlar", [])) for s in asl["savollar"]),
        "source_diagram_count": len(manbada),
        "missing_diagram_count": len([q for q in manbada
                                      if not q["workbook_has_diagram"]]),
        "partial_diagram_count": len([q for q in manbada
                                      if q["workbook_has_diagram"]
                                      and not q["diagram_complete"]]),
        "safe_crop_count": len(baholar) - qayta,
        "redrawn_diagram_count": qayta,
        "soft_diagram_count": yumshoq,
        "blurred_diagram_count": oqilmas - qayta if oqilmas > qayta else 0,
        "matn_rasm_count": sum(1 for s in asl["savollar"]
                               if s.get("savol_rejimi") == "MATN_RASM"),
        "duplicate_number_count": len([x for x in ish_qa.get("QUESTION", [])
                                       if "raqam" in x]),
        "formula_heavy_count": sum(1 for s in asl["savollar"]
                                   if formula.ogirmi(s["matn"])),
        "source_unclear_count": len(ish_qa.get("FORMULA_REVIEW", [])),
        "formula_failure_count": len(ish_qa.get("FORMULA", [])),
        "practice_leakage_count": len(naz_qa.get("QUESTION_LEAKAGE_QA", [])),
        "source_leakage_count": (len(ish_qa.get("SOURCE_HIDING", []))
                                 + len(naz_qa.get("SOURCE_HIDING_QA", []))),
        "work_area_label_count": _yorliq_soni(pdf),
        "theory_block_count": _nazariya_bloklari(naz),
        "review_open_count": len(ochiq),
        "open_physics_issue_count": len(fizik_ochiq),
        "open_language_issue_count": len(til_ochiq),
        "theory_status": naz.get("holat", "NAZARIYA_KUTILMOQDA"),
        "auto_publish": False,
    }

    manifest["auto_qa"] = "PASS" if not any(ish_qa.values()) else "FAIL"
    manifest["theory_qa"] = ("PASS" if naz and not any(naz_qa.values())
                             else ("FAIL" if naz else "YO'Q"))
    manifest["human_physics_review"] = (
        "PASS" if naz and not fizik_ochiq else "KUTILMOQDA")
    manifest["language_review"] = (
        "PASS" if naz and not til_ochiq else "KUTILMOQDA")
    manifest["workbook_status"] = qa.publish_holati(raqam, ish_qa).split(" ")[0]
    manifest["publish_eligible"] = nashrga_yaroqli(manifest)
    return manifest


def _yorliq_soni(pdf: Path) -> int:
    """Student PDFda ish maydoni yorlig'i qolganmi (21-band)."""
    if not pdf.exists():
        return 0
    matn = "\n".join(b.get_text() for b in fitz.open(pdf))
    return sum(matn.count(t) for t in
               ("ISHLASH UCHUN JOY", "YECHIM UCHUN JOY",
                "CHIZMA VA HISOB UCHUN JOY", "CHIZMA UCHUN JOY"))


def _nazariya_bloklari(naz: dict) -> int:
    if not naz:
        return 0
    soni = len(naz.get("nazariya", []))
    for kalit in ("formulalar", "belgilar", "nima_uchun", "adashmang",
                  "tartib", "maqsad"):
        if naz.get(kalit):
            soni += 1
    return soni + len(naz.get("namunalar", []))


def nashrga_yaroqli(m: dict) -> bool:
    """42-band: hamma shart bajarilgandagina texnik imkon beriladi."""
    return (
        m["question_count"] > 0
        and m["auto_qa"] == "PASS"
        and m["theory_qa"] == "PASS"
        and m["formula_failure_count"] == 0
        and m["missing_diagram_count"] == 0
        and m["partial_diagram_count"] == 0
        and m["practice_leakage_count"] == 0
        and m["source_leakage_count"] == 0
        and m["work_area_label_count"] == 0
        and m["blurred_diagram_count"] == 0
        and m["duplicate_number_count"] == 0
        and m["review_open_count"] == 0
        and m["human_physics_review"] == "PASS"
        and m["language_review"] == "PASS"
        and m["theory_status"] in TASDIQ_HOLATLARI
    )


def hisobot(m: dict) -> str:
    """53-band: mavzu bo'yicha yakuniy hisobot."""
    qator = [
        f"YAKUNIY HISOBOT — {m['topic_id']}-mavzu · {m['topic_name']}",
        f"  generator {m['generator_version']} · QA {m['qa_version']}",
        "",
        f"  Questions              {m['question_count']}",
        f"  Pages                  {m['page_count']}",
        f"  Source diagrams        {m['source_diagram_count']}",
        f"  Workbook diagrams      {m['diagram_count']}",
        f"  Missing diagrams       {m['missing_diagram_count']}",
        f"  Safe source crops      {m['safe_crop_count']}",
        f"  Redrawn diagrams       {m['redrawn_diagram_count']}",
        f"  Soft diagrams          {m['soft_diagram_count']}",
        f"  Blurred diagrams       {m['blurred_diagram_count']}",
        f"  Partial diagrams       {m['partial_diagram_count']}",
        f"  Formula-heavy savol    {m['formula_heavy_count']}",
        f"  Formula failures       {m['formula_failure_count']}",
        f"  Source unclear         {m['source_unclear_count']}",
        f"  MATN_RASM fallback     {m['matn_rasm_count']}",
        f"  Duplicate numbering    {m['duplicate_number_count']}",
        f"  Practice leakage       {m['practice_leakage_count']}",
        f"  Source leakage         {m['source_leakage_count']}",
        f"  Work-area labels       {m['work_area_label_count']}",
        "",
        f"  Theory blocks          {m['theory_block_count']}",
        f"  Open physics issues    {m['open_physics_issue_count']}",
        f"  Open language issues   {m['open_language_issue_count']}",
        "",
        f"  Auto QA                {m['auto_qa']}",
        f"  Theory QA              {m['theory_qa']}",
        f"  Human physics review   {m['human_physics_review']}",
        f"  Language review        {m['language_review']}",
        "",
        f"  Theory status          {m['theory_status']}",
        f"  Workbook status        {m['workbook_status']}",
        f"  Publish eligible       {m['publish_eligible']}",
        f"  Auto publish           {m['auto_publish']}",
    ]
    return "\n".join(qator)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raqam = int(sys.argv[1])
    m = yigib_ol(raqam)
    papka = FIZIKA / "workbook" / f"{raqam:03d}"
    (papka / "manifest.json").write_text(
        json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(hisobot(m))
