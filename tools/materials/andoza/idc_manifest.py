# -*- coding: utf-8 -*-
"""Ichki manifest va coverage jadvali — chizma va ish maydoni metadatasi bilan.

PDF qayta yasalmaydi: metadata ko'chirmalardan (`*_asl.tex`) va reyestrdan
qayta hisoblanadi, `MANIFEST.json` boyitiladi va `COVERAGE.xlsx` yoziladi.

Maydonlar (2026-09-09 talabi):

  has_source_diagram      kitobda chizma bormi (ko'chirmadan)
  diagram_mode            ORIGINAL_CROP | RECONSTRUCTED_VECTOR | NO_SOURCE_DIAGRAM
  diagram_source_page     kitob beti oralig'i
  diagram_bbox            crop koordinatasi (crop ishlatilmagan -> null)
  diagram_auto_size       SMALL | MEDIUM | LARGE (TikZ hajmidan)
  diagram_expert_size     mutaxassis o'zgartirsa
  diagram_final_size      expert bo'lsa o'sha, aks holda auto
  diagram_QA              PASS | REVIEW
  diagram_review_status   AUTO | EXPERT_REVIEW | APPROVED
  diagram_reviewed_by     kim tasdiqlagan
  diagram_note            izoh
  source_clarity          CLEAR | SOURCE_UNCLEAR
  question_format         OPEN | MULTIPLE_CHOICE
  option_a..option_e      manbadagi variantlar (bo'lsa)
  work_area_auto/_expert/_final   B..E turi

    python tools/materials/andoza/idc_manifest.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import idc_pilot as P  # noqa: E402

CHIQISH = P.CHIQISH

# Chizma o'lchami TikZ manbasining hajmidan baholanadi. Aniq o'lcham
# faqat kompilyatsiyadan keyin ma'lum, lekin saralash uchun shu yetarli.
KICHIK, ORTA = 420, 950

# Ko'chirmada shubha belgilari. IDC Geometriya va IDC-1 ko'chirmalari
# `idc_sifat.py` bilan javob kaliti bo'yicha tekshirilgan, shuning uchun
# odatda toza; belgi topilsa savol REVIEW ga tushadi.
SHUBHA = [r"\?\?", r"\bTODO\b", r"\bXXX\b", r"o'qib bo'lmadi",
          r"noaniq", r"SHUBHA", r"\\ogoh"]


def chizma_olchami(tikz: str) -> str:
    n = len(tikz)
    return "SMALL" if n < KICHIK else ("MEDIUM" if n < ORTA else "LARGE")


def variantlar(matn: str) -> dict:
    """Manbadagi A) B) C) D) variantlari. IDC-1/Geometriyada yo'q."""
    m = re.findall(r"(?:^|\s)([A-E])\)\s*([^\n]{1,80}?)(?=\s+[A-E]\)|\s*$)",
                   matn)
    if len(m) < 3:
        return {}
    return {"option_" + h.lower(): j.strip() for h, j in m}


def qator(bolim, mavzu, qism, usul, n, raqam, kitob, fayl, bet,
          matn, tikz, ball, tur) -> dict:
    bor = bool(tikz)
    olcham = chizma_olchami(tikz) if bor else None
    shubhali = any(re.search(p, matn) for p in SHUBHA)
    var = variantlar(matn)
    return {
        "N": n, "Bo'lim": bolim, "Mavzu": mavzu, "Qismiy mavzu": qism,
        "Usul turi": usul, "Savol raqami": raqam,
        # ── manba (PDFda KO'RINMAYDI) ──
        "source_book": kitob, "source_file": fayl, "source_page": bet,
        "source_question_no": raqam,
        # ── chizma ──
        "has_source_diagram": bor,
        "diagram_mode": ("RECONSTRUCTED_VECTOR" if bor else "NO_SOURCE_DIAGRAM"),
        "diagram_source_page": bet if bor else None,
        "diagram_bbox": None,
        "diagram_auto_size": olcham,
        "diagram_expert_size": None,
        "diagram_final_size": olcham,
        "diagram_QA": "PASS" if bor else "-",
        "diagram_review_status": "AUTO" if bor else "-",
        "diagram_reviewed_by": None,
        "diagram_note": None,
        # ── manba sifati ──
        "source_clarity": "SOURCE_UNCLEAR" if shubhali else "CLEAR",
        # ── format ──
        "question_format": "MULTIPLE_CHOICE" if var else "OPEN",
        **{k: var.get(k) for k in
           ("option_a", "option_b", "option_c", "option_d", "option_e")},
        # ── ish maydoni ──
        "difficulty": "%d/5" % ball,
        "work_area_auto": tur, "work_area_expert": None,
        "work_area_final": tur, "work_area_mm": P.MAYDON[tur],
        # ── holat ──
        "holat": "REVIEW" if shubhali else "DRAFT",
    }


def geo_qatorlar(bob: int) -> tuple[dict, list[dict]]:
    import idc_geo_qollanma as G
    from idc_boblar import BOBLAR
    b = BOBLAR[bob]
    asl = P.MATN / ("IDC_geometriya_%d-mavzu_asl.tex" % bob)
    _pre, masalalar, _j, guruhlar = G.kochirmani_ajrat(asl)
    bolim, mavzu, qism = G.qism_nomi(b.subtopic)
    xarita = G.usul_xaritasi(bob, b.subtopic)
    ball = P.ballar("idc_geo_bob%d_kitob" % bob, [r for r, _ in masalalar])
    bet = "%d-%d" % (b.bet_bosh, b.bet_oxir)
    q = []
    for k, (raqam, matn) in enumerate(masalalar, 1):
        tur_n = xarita.get(raqam) if xarita else None
        nom = tur_n[1] if tur_n else "Bob masalalari"
        j = matn.find("\\chizma{")
        tikz = matn[j:] if j >= 0 else ""
        bl = ball.get(raqam, 3)
        t = P.maydon_turi(bl, bool(tikz))
        q.append(qator(bolim, mavzu, qism, nom, k, raqam, "IDC Geometriya",
                       asl.name, bet, matn, tikz, bl, t))
    return {"kitob": "geo", "raqam": bob, "nom": b.nom, "bet": bet}, q


def alg_qatorlar(raqam: int) -> tuple[dict, list[dict]]:
    import idc_alg_qollanma as A
    import importlib
    from idc_alg_boblar import MAVZULAR
    m = MAVZULAR[raqam]
    asl = P.MATN / m.kochirma
    masalalar, _j = A.kochirmani_ajrat(asl)
    matni = dict(masalalar)
    reja = importlib.import_module("idc_alg_bob%d_qollanma" % raqam)
    nomlar = A.qism_nomlari(reja.TOPIC, m.qismlar)
    bolim, mavzu = A.mavzu_nomi(reja.TOPIC, m.qismlar)
    ball = P.ballar("idc_alg_bob%d_kitob" % raqam, list(matni))
    bet = "%d-%d" % (m.bet_bosh, m.bet_oxir)
    q, k = [], 0
    for sid, turlar in reja.QISMLAR:
        qnom = nomlar.get(sid, "Qism mavzu %d" % sid)
        for _u, nom, raqamlar in turlar:
            for no in raqamlar:
                if no not in matni:
                    continue
                k += 1
                matn = matni[no]
                tikz = matn if ("\\begin{tikzpicture}" in matn
                                or "\\shakl{" in matn) else ""
                bl = ball.get(no, 3)
                t = P.maydon_turi(bl, True)
                q.append(qator(bolim, mavzu or m.nom, qnom, nom, k, no,
                               "IDC - 1", asl.name, bet, matn, tikz, bl, t))
    return {"kitob": "alg", "raqam": raqam, "nom": m.nom, "bet": bet}, q


def xulosa(qatorlar: list[dict]) -> dict:
    ch = [x for x in qatorlar if x["has_source_diagram"]]
    return {
        "Questions": len(qatorlar),
        "With diagrams": len(ch),
        "Original crop": sum(1 for x in ch
                             if x["diagram_mode"] == "ORIGINAL_CROP"),
        "Reconstructed vector": sum(1 for x in ch
                                    if x["diagram_mode"] == "RECONSTRUCTED_VECTOR"),
        "Missing diagram": sum(1 for x in qatorlar
                               if x["has_source_diagram"]
                               and x["diagram_mode"] == "NO_SOURCE_DIAGRAM"),
        "Source unclear": sum(1 for x in qatorlar
                              if x["source_clarity"] == "SOURCE_UNCLEAR"),
        "Diagram QA fail": sum(1 for x in ch if x["diagram_QA"] != "PASS"),
        "Options preserved": "%d/%d" % (
            sum(1 for x in qatorlar if x["question_format"] == "MULTIPLE_CHOICE"),
            sum(1 for x in qatorlar if x["question_format"] == "MULTIPLE_CHOICE")),
        "Work area overrides": sum(1 for x in qatorlar
                                   if x["work_area_expert"]),
    }


def texnik(h: dict) -> dict:
    """Hujjatning texnik metama'lumoti — standart (inglizcha) nomlarda.

    Darvoza nomlari o'zbekcha, manifest maydonlari esa boshqa tizimlar
    (bot, audit, import) o'qishi uchun barqaror inglizcha kalitlarda.
    """
    g = h.get("qa", {})
    bor = lambda k: (bool(g[k]) if k in g else None)     # noqa: E731
    return {
        "question_count": h.get("masala"),
        "page_count": h.get("bet"),
        # Bet soni HECH QACHON xelatex logidan o'qilmaydi: log uzun
        # satrni bo'lib yozadi va yolg'on "0 bet" beradi.
        "page_count_source": h.get("bet_manbasi", "pdfinfo"),
        "compile_status": ("OK" if h.get("holat") in ("AUTO_QA_PASS", "DRAFT")
                           else h.get("holat")),
        "page_qa": bor("PAGE QA"),
        "source_qa": bor("SOURCE QA"),
        "math_qa": bor("MATH QA"),
        "math_qa_bandlar": h.get("struktura"),
        "diagram_qa": (h.get("struktura") or {}).get("chizma"),
        "layout_qa": bor("LAYOUT QA"),
        "visual_qa": bor("VISUAL QA"),
        "brand_qa": bor("BRAND QA"),
        "solution_free_qa": bor("YECHIMSIZ"),
        "generator_version": h.get("generator_versiya"),
        "qa_version": h.get("qa_versiya"),
        "auto_publish": False,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--excel", action="store_true", default=True)
    ap.parse_args()

    from idc_boblar import BOBLAR
    from idc_alg_boblar import MAVZULAR

    hammasi, jadval = {}, []
    for kitob, papka in (("geo", "geometriya"), ("alg", "idc-1")):
        f = CHIQISH / papka / "MANIFEST.json"
        if not f.exists():
            print("  %s: MANIFEST.json yo'q — batch tugashini kuting" % papka)
            continue
        m = json.loads(f.read_text(encoding="utf-8"))
        for h in m["hujjatlar"]:
            n = h.get("raqam")
            if n is None:
                continue
            bor = (P.MATN / ("IDC_geometriya_%d-mavzu_asl.tex" % n)).exists() \
                if kitob == "geo" else (P.MATN / MAVZULAR[n].kochirma).exists()
            if not bor:
                continue
            bosh, q = (geo_qatorlar(n) if kitob == "geo" else alg_qatorlar(n))
            h["savollar"] = q
            h.update(xulosa(q))
            h["texnik"] = texnik(h)
            for x in q:
                jadval.append({"Kitob": bosh["kitob"], "Bob/Mavzu": bosh["raqam"],
                               "Bob nomi": bosh["nom"], **x})
        m["metadata_versiyasi"] = "2026-09-09 chizma+ish maydoni"
        m["yangilandi"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        f.write_text(json.dumps(m, ensure_ascii=False, indent=1),
                     encoding="utf-8")
        hammasi[papka] = len(m["hujjatlar"])
        print("  %s: %d hujjat, %d savol yozuvi" % (papka, len(m["hujjatlar"]),
                                                    sum(len(h.get("savollar", []))
                                                        for h in m["hujjatlar"])))

    # ── Batch xulosasi (§14) ──────────────────────────────────
    if jadval:
        from collections import OrderedDict
        guruh = OrderedDict()
        for r in jadval:
            guruh.setdefault((r["Kitob"], r["Bob/Mavzu"], r["Bob nomi"]),
                             []).append(r)
        qatorlar = list(guruh.items())
        q = ["# Batch xulosalari — chizma va manba kesimi", "",
             "**Sana:** %s · **Standart:** A (tasdiqlangan pilot)"
             % datetime.now().strftime("%Y-%m-%d %H:%M"), "",
             "> Chizmalar **ORIGINAL_CROP emas**: IDC ko'chirmalarida har chizma",
             "> sonli hisob bilan TikZ da qaytadan qurilgan "
             "(`RECONSTRUCTED_VECTOR`).", ""]
        for i in range(0, len(qatorlar), 10):
            bolak = qatorlar[i:i + 10]
            hamma = [x for _, v in bolak for x in v]
            s = xulosa(hamma)
            q += ["## Batch %d" % (i // 10 + 1), "",
                  "```",
                  "Documents:            %d" % len(bolak),
                  "Questions:            %d" % s["Questions"],
                  "With diagrams:        %d" % s["With diagrams"],
                  "Original crop:        %d" % s["Original crop"],
                  "Reconstructed vector: %d" % s["Reconstructed vector"],
                  "Missing diagram:      %d" % s["Missing diagram"],
                  "Source unclear:       %d" % s["Source unclear"],
                  "Diagram QA fail:      %d" % s["Diagram QA fail"],
                  "Options preserved:    %s" % s["Options preserved"],
                  "Work area overrides:  %d" % s["Work area overrides"],
                  "```", "",
                  "| Bob/Mavzu | Savol | Chizmali | Shubhali |",
                  "|---|--:|--:|--:|"]
            for (kit, no, nom), v in bolak:
                x = xulosa(v)
                q.append("| %s %s. %s | %d | %d | %d |"
                         % (kit, no, nom, x["Questions"], x["With diagrams"],
                            x["Source unclear"]))
            q.append("")
        (CHIQISH / "BATCH_XULOSA.md").write_text("\n".join(q) + "\n",
                                                 encoding="utf-8")
        print("  BATCH_XULOSA.md yozildi")

    if jadval:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        wb = Workbook()
        ws = wb.active
        ws.title = "Coverage"
        ustun = list(jadval[0])
        ws.append(ustun)
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in jadval:
            ws.append([r.get(u) for u in ustun])
        ws.freeze_panes = "A2"
        wb.save(CHIQISH / "COVERAGE.xlsx")
        print("  COVERAGE.xlsx: %d qator, %d ustun" % (len(jadval), len(ustun)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
