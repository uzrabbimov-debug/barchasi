# -*- coding: utf-8 -*-
"""FIZIKA — AKTIVATSIYA MANIFESTLARI (I, J, K bandlari va matritsa).

To'rt fayl:

  THEORY_UPLOAD_MANIFEST.csv     143 mavzu — yuklashga tayyor PDF
  VIDEO_PRODUCTION_GAPS.csv      video holati, 3 arxiv-mavzu alohida
  MOCK_ACTIVATION_GAPS.csv       BARCHA mock nomzodlari
  CONTENT_ACTIVATION_MATRIX.csv  mavzu x aktivatsiya to'siqlari

MOCK NOMZODLARI. «11 ta bor» degan javob yetarli emas: manbada
yana imtihon variantlari turibdi. Shuning uchun nomzodlar IKKI
tomondan yig'iladi —

  qurilgan mock   `fanlar/fizika/mocktest/UZZEHN_MOCK_FIZIKA_*`;
  manba varianti  «Fizika Mock testlar» dagi PDF va DOCX lar.

Bir imtihon ikki formatda (PDF + DOCX) bo'lishi mumkin, shuning
uchun nomzod KIMLIGI fayl nomidagi SANA (yoki variant raqami)
bo'yicha aniqlanadi va ikki format bitta nomzod bo'lib sanaladi.
Aks holda 50 ga yetish uchun bitta imtihon ikki marta sanalardi.

HOLATLAR:
  VALID_NOW                     bazada va NASHRDA — bot bugun beradi
  ACTIVATABLE_AFTER_TECH_FIX    qurilgan, lekin bazada yo'q/nashrsiz
  ACTIVATABLE_AFTER_EXPERT      manba bor, yig'ilmagan — kalit ekspert
                                tekshiruvini talab qiladi
  DUPLICATE                     hujjatda takror deb qayd etilgan
  INVALID                       yaroqsiz (masalan qulf fayli)
  SOURCE_MISSING                nomzod bor, lekin fayli yo'q

Hech narsa yuklanmaydi, nashr qilinmaydi, Telegramga chiqarilmaydi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
MAQSAD = 50
SANA = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")
VARIANT_RAQAM = re.compile(r"sertifikat\s+(\d+(?:-\d+)?)\s*(?:\(|$|\.)", re.I)
SMENA = re.compile(r"(\d)-smena", re.I)


def csv_oqi(yol: Path) -> list[dict]:
    if not yol.exists():
        return []
    return list(csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"))


def imtihon_kimligi(nom: str) -> str:
    """Fayl nomidan imtihon kimligi: sana (+smena) yoki variant raqami."""
    s = SANA.search(nom)
    sm = SMENA.search(nom)
    if s:
        return f"{s.group(3)}-{s.group(2)}-{s.group(1)}" + (
            f"/{sm.group(1)}-smena" if sm else "")
    v = VARIANT_RAQAM.search(nom)
    if v:
        return f"variant-{v.group(1)}"
    return "nom:" + re.sub(r"\s+", " ", nom.lower()).strip()


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/fizika_bank.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--audit", default="audit/fizika")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    audit = Path(a.audit)
    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row

    # ── K: NAZARIYA ──────────────────────────────────────────────
    nazariya = csv_oqi(audit / "THEORY_MANIFEST.csv")
    tqatorlar = []
    for r in nazariya:
        pdf = r["oquvchi_paket"] or r["nazariya_pdf"]
        yol = ildiz / pdf if pdf else None
        bayt = yol.stat().st_size if yol and yol.exists() else 0
        tqatorlar.append({
            "topic_id": r["topic_id"], "topic_code": r["topic_code"],
            "topic": r["topic"], "canonical_id": r["canonical_id"],
            "oquvchi_pdf": r["oquvchi_paket"],
            "oqituvchi_pdf": r["oqituvchi_yechim"],
            "mashq_pdf": r["mashq_pdf"],
            "bayt": bayt,
            "telegram_limitida": "HA" if bayt < 50 * 1024 * 1024 else "YO'Q",
            "bazada_lessons_yozuvi": "YO'Q",
            "tg_file_id": "",
            "holat": "CONTENT_READY_UPLOAD_PENDING" if bayt
                     else "THEORY_MISSING",
            "MISSING_THEORY_EMAS": "HA",
            "yuklash_qilindimi": "YO'Q — bu fazada Telegramga yuklash yo'q",
            "keyingi_qadam": "lessons ga yozuv + Telegram upload (ruxsatdan keyin)",
        })

    # ── J: VIDEO ─────────────────────────────────────────────────
    video = csv_oqi(audit / "VIDEO_MANIFEST.csv")
    vqatorlar, vsanoq = [], Counter()
    kanonik_qoplangan = set()
    for r in video:
        h = r["holat"]
        if h == "VIDEO_READY_TELEGRAM":
            daraja = "CANONICAL_READY"
            kanonik_qoplangan.add(r["topic_code"])
        elif h == "VIDEO_WRONG_TAXONOMY":
            daraja = "MAPPING_REVIEW"
        elif h == "VIDEO_MISSING":
            daraja = "MISSING_NEEDS_PRODUCTION"
        else:
            daraja = "ARCHIVE_ONLY"
        if r["lesson_id"]:
            vsanoq[daraja] += 1
        vqatorlar.append({
            "lesson_id": r["lesson_id"], "topic_id": r["topic_id"],
            "topic_code": r["topic_code"], "topic": r["topic"],
            "title": r["title"], "tg_file_id_bormi": r["tg_file_id_bormi"],
            "lokal_fayl": "YO'Q — diskda fizika videosi 0",
            "holat": h, "aktivatsiya_darajasi": daraja,
            "izoh": ("arxiv mavzuga bog'langan: kanonik mavzuda ko'rinmaydi, "
                     "moslik INSON ko'rigini talab qiladi"
                     if daraja == "MAPPING_REVIEW" else
                     "kanonik mavzuda ko'rinadi" if daraja == "CANONICAL_READY"
                     else "video ishlab chiqarish kerak (to'qib chiqarilmaydi)"),
        })

    # ── I: MOCK ──────────────────────────────────────────────────
    mocklar = csv_oqi(audit / "MOCK_INVENTORY.csv")
    bazadagi = {r["slug"]: dict(r) for r in c.execute(
        "select * from mock_tests where subject_id=?", (FIZIKA,))}
    nashrda = {s for s, m in bazadagi.items() if m["is_published"]}
    bosh_readme = (ildiz / "fanlar/fizika/mocktest/README.md").read_text(
        encoding="utf-8")

    mqatorlar, msanoq = [], Counter()
    ishlatilgan: set[str] = set()
    for m in mocklar:
        raqam = m["mock"].split("_")[-1]
        satr = m["manba_qatori"]
        # Qurilgan mockning manbasi README jadvalidan olinadi.
        for s in SANA.finditer(satr):
            ishlatilgan.add(imtihon_kimligi(s.group(0) + (
                " 1-smena" if "1-smena" in satr else
                " 2-smena" if "2-smena" in satr else "")))
        # «Milliy sertifikat 6 / 8 (j.b).pdf» — bitta qatorda IKKI variant.
        # Faqat birinchisini olish 8-variantni «ishlatilmagan» qilib
        # ko'rsatardi, ya'ni bitta imtihon ikki marta sanalardi.
        for v in re.finditer(r"(?:sertifikat|/|,)\s*(\d{1,2}(?:-\d+)?)\b", satr):
            ishlatilgan.add(f"variant-{v.group(1)}")
        bazada = any(m["mock"].lower() in s.lower() for s in bazadagi)
        nashr = any(m["mock"].lower() in s.lower() for s in nashrda)
        holat = ("VALID_NOW" if nashr else
                 "ACTIVATABLE_AFTER_TECH_FIX" if m["holat"] == "VALID_UNIQUE"
                 else "ACTIVATABLE_AFTER_EXPERT")
        msanoq[holat] += 1
        mqatorlar.append({
            "nomzod": m["mock"], "tur": "QURILGAN_MOCK",
            "imtihon_kimligi": satr[:80] or "README jadvalida ko'rsatilgan",
            "fayl": m["savollar_pdf"],
            "savol_soni": m["savol_soni"],
            "bazada": "HA" if bazada else "YO'Q",
            "nashrda": "HA" if nashr else "YO'Q",
            "muallif": m["muallif"], "muallif_dalili": m["muallif_dalili"],
            "holat": holat,
            "to_siq": ("" if holat == "VALID_NOW" else
                       "bazaga import + nashr (kod/ma'lumot ishi)"
                       if holat == "ACTIVATABLE_AFTER_TECH_FIX"
                       else "ekspert ko'rigi"),
        })

    # Bazadagi mocklar QURILGAN mock papkalariga mos kelmaydi: ular
    # boshqa, eskiroq to'plam (`ms-f-01-tayanch`, `qol-…`). Shuning
    # uchun ular ALOHIDA nomzod bo'lib sanaladi — aks holda «bugun
    # botda nechta mock bor» degan savol javobsiz qolardi.
    for slug, m in bazadagi.items():
        soni = c.execute("select count(*) from mock_test_items where mock_id=?",
                         (m["id"],)).fetchone()[0]
        holat = ("VALID_NOW" if m["is_published"] else
                 "ACTIVATABLE_AFTER_EXPERT" if m["is_manual"]
                 else "ACTIVATABLE_AFTER_TECH_FIX")
        msanoq[holat] += 1
        mqatorlar.append({
            "nomzod": slug, "tur": "BAZADAGI_MOCK",
            "imtihon_kimligi": m["name"],
            "fayl": m["variant_path"] or "",
            "savol_soni": soni,
            "bazada": "HA", "nashrda": "HA" if m["is_published"] else "YO'Q",
            "muallif": "", "muallif_dalili": "hujjat dalili yo'q",
            "holat": holat,
            "to_siq": ("" if m["is_published"] else
                       "qo'lda kiritilgan mock — ekspert ko'rigi"
                       if m["is_manual"] else "nashr qarori"),
        })

    manba_tomiri = ildiz / ("mavzularboyicha/fizika/Ruziyev Akram Fizika milliy"
                            " sertifikat/Fizika Mock testlar")
    guruh: dict[str, list[Path]] = defaultdict(list)
    for yol in list(manba_tomiri.glob("*.pdf")) + list(
            manba_tomiri.glob("Milliy sertifikat doc/*.docx")):
        if yol.name.startswith("~$"):
            continue
        guruh[imtihon_kimligi(yol.name)].append(yol)

    # DOCX nomzodlarining MATN izi: nomi har xil, mazmuni bir xil
    # hujjatlar («na'muna» ikki nusxada) mexanik aniqlansin.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.kontent_audit.fizika_oraliq_ajrat import oqim as docx_oqim
    matn_izi: dict[str, str] = {}
    matn_uzunligi: dict[str, int] = {}
    for kimligi, fayllar in guruh.items():
        for f in fayllar:
            if f.suffix.lower() == ".docx":
                matn, *_ = docx_oqim(f)
                if matn:
                    tekis = re.sub(r"\s+", " ", matn).strip()
                    matn_izi[kimligi] = hashlib.sha256(
                        tekis.encode("utf-8")).hexdigest()
                    matn_uzunligi[kimligi] = len(tekis)
                break
    iz_sanoq = Counter(matn_izi.values())

    for kimligi, fayllar in sorted(guruh.items()):
        if kimligi in ishlatilgan:
            continue                     # qurilgan mock allaqachon oldi
        iz = matn_izi.get(kimligi)
        takror = ("1-5" in kimligi or any("1-5" in f.name for f in fayllar)
                  or (iz and iz_sanoq[iz] > 1 and kimligi != sorted(
                      k for k, v in matn_izi.items() if v == iz)[0]))
        # 45 savollik variant uchun hujjat matni juda qisqa bo'lsa, u
        # to'liq variant emas — «nomzod» deb sanash 50 raqamini
        # sun'iy to'ldirish bo'lardi.
        qisqa = 0 < matn_uzunligi.get(kimligi, 10 ** 6) < 3000
        holat = ("DUPLICATE" if takror else
                 "INVALID" if qisqa else "ACTIVATABLE_AFTER_EXPERT")
        msanoq[holat] += 1
        mqatorlar.append({
            "nomzod": kimligi, "tur": "MANBA_VARIANTI",
            "imtihon_kimligi": kimligi,
            "fayl": " | ".join(str(f.relative_to(ildiz)) for f in fayllar),
            "savol_soni": "UNKNOWN — hujjatdan ajratilmagan",
            "bazada": "YO'Q", "nashrda": "YO'Q",
            "muallif": "", "muallif_dalili": "papka nomi — HUJJAT DALILI YO'Q",
            "holat": holat,
            "to_siq": ("README: «1-5» varianti 6–10 ning qayta tartiblangan "
                       "nusxasi" if takror
                       else f"hujjat matni {matn_uzunligi.get(kimligi, 0)} "
                            "belgi — 45 savollik variant emas" if qisqa
                       else "yig'ish + kalit ekspert tekshiruvi"),
        })

    aktivlashadi = (msanoq["VALID_NOW"] + msanoq["ACTIVATABLE_AFTER_TECH_FIX"]
                    + msanoq["ACTIVATABLE_AFTER_EXPERT"])
    haqiqiy_bosh = max(0, MAQSAD - aktivlashadi)

    # ── MATRITSA ─────────────────────────────────────────────────
    toliqlik = {r["topic_code"]: r for r in csv_oqi(audit / "CONTENT_COMPLETENESS.csv")}
    daraja_korik = {r["topic_code"]: r for r in csv_oqi(
        audit / "DIFFICULTY_MAPPING_REVIEW.csv")}
    oraliq = csv_oqi(audit / "INTERMEDIATE_TESTS_FINAL.csv")
    oraliq_mavzu = Counter(r["kanonik_topic_code"] for r in oraliq
                           if r["kanonik_topic_code"])
    oraliq_bolim = Counter(r["kanonik_bolim"] for r in oraliq
                           if r["kanonik_bolim"])
    video_mavzu = {r["topic_code"]: r for r in vqatorlar if r["lesson_id"]}
    nazariya_mavzu = {r["topic_code"]: r for r in tqatorlar}

    xqatorlar, xsanoq = [], Counter()
    for kod, t in toliqlik.items():
        och = int(t["savol_oquvchiga"])
        to_siqlar = []
        if nazariya_mavzu.get(kod, {}).get("holat") != "THEORY_IN_DB":
            to_siqlar.append("THEORY_UPLOAD_PENDING")
        v = video_mavzu.get(kod)
        if not v:
            to_siqlar.append("VIDEO_MISSING")
        elif v["aktivatsiya_darajasi"] == "MAPPING_REVIEW":
            to_siqlar.append("VIDEO_MAPPING_REVIEW")
        if t["daraja_bayrogi"]:
            to_siqlar.append("L1_L5_UNCLASSIFIED")
        if kod in daraja_korik:
            to_siqlar.append("DIFFICULTY_MAPPING_HUMAN_REVIEW")
        if not (oraliq_mavzu.get(kod) or oraliq_bolim.get(t["section"])):
            to_siqlar.append("INTERMEDIATE_TEST_NOT_MAPPED")
        else:
            to_siqlar.append("INTERMEDIATE_TEST_EXPERT_PENDING")
        if och == 0:
            to_siqlar.append("NO_STUDENT_VISIBLE_QUESTION")

        tayyor = not to_siqlar
        holat = ("ACTIVE_FULL" if tayyor else
                 "ACTIVE_PARTIAL" if och else "BLOCKED")
        xsanoq[holat] += 1
        xqatorlar.append({
            "topic_id": t["topic_id"], "topic_code": kod, "topic": t["topic"],
            "section": t["section"],
            "savol_oquvchiga": och,
            "savol_karantin": t["savol_karantin"],
            "nazariya": nazariya_mavzu.get(kod, {}).get("holat", "?"),
            "video": (v["aktivatsiya_darajasi"] if v else "MISSING_NEEDS_PRODUCTION"),
            "oraliq_test": ("BOLIM_MOS" if oraliq_bolim.get(t["section"])
                            else "MAVZU_MOS" if oraliq_mavzu.get(kod)
                            else "MOS_TOPILMADI"),
            "L1_L5": "UNCLASSIFIED" if t["daraja_bayrogi"] else "TO'LIQ",
            "daraja_korigi": "INSON_KORIGI" if kod in daraja_korik else "XAVFSIZ",
            "to_siqlar": " ".join(to_siqlar),
            "to_siq_soni": len(to_siqlar),
            "aktivatsiya_holati": holat,
        })

    fayllar = {
        "THEORY_UPLOAD_MANIFEST.csv": tqatorlar,
        "VIDEO_PRODUCTION_GAPS.csv": vqatorlar,
        "MOCK_ACTIVATION_GAPS.csv": mqatorlar,
        "CONTENT_ACTIVATION_MATRIX.csv": xqatorlar,
    }
    for nom, qat in fayllar.items():
        y = audit / nom
        y.parent.mkdir(parents=True, exist_ok=True)
        with open(y, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qat[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qat)
        print(f"{len(qat):>5} qator  ->  {y}")

    print("\n-- NAZARIYA --")
    print(f"   {sum(1 for r in tqatorlar if r['holat'] == 'CONTENT_READY_UPLOAD_PENDING')}"
          f"  CONTENT_READY_UPLOAD_PENDING")
    print(f"   {sum(1 for r in tqatorlar if r['holat'] == 'THEORY_MISSING')}"
          f"  THEORY_MISSING")
    print("\n-- VIDEO (bazadagi 11 dars) --")
    for k, v in vsanoq.most_common():
        print(f"   {v:>4}  {k}")
    print(f"   kanonik qoplangan mavzu: {len(kanonik_qoplangan)}")
    print("\n-- MOCK --")
    for k in ("VALID_NOW", "ACTIVATABLE_AFTER_TECH_FIX",
              "ACTIVATABLE_AFTER_EXPERT", "DUPLICATE", "INVALID",
              "SOURCE_MISSING"):
        print(f"   {msanoq.get(k, 0):>4}  {k}")
    print(f"   nomzod jami: {len(mqatorlar)}")
    print(f"   REAL_CONTENT_GAP_TO_50 = {haqiqiy_bosh}")
    print("\n-- AKTIVATSIYA MATRITSASI --")
    for k, v in xsanoq.most_common():
        print(f"   {v:>4}  {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
