# -*- coding: utf-8 -*-
"""Fizika savol bankini supurib, xato sinflarini ro'yxatga oladi.

FAQAT O'QIYDI. Bazaga hech narsa yozmaydi -- maqsad tuzatishdan oldin
nima bilan ish ko'rayotganimizni aniq bilish.

Nega bitta qoida yetmaydi: izohdagi javob harfi kalitga zid bo'lishi
bir necha xil ko'rinishda uchraydi. `Javob: B` shakli eng ko'zga
tashlanadigani, lekin ID 33710 da harf prozada keladi ("Faqat A da
ikkala shart ham bor"), ID 33712 da esa qavs ichida ("E variant --
aylana bo'ylab"). Yagona regex bilan supurilsa, shu ikkinchi va
uchinchi ko'rinish ko'rinmay qoladi.

Chiqish:
    docs/FIZIKA-SUPURGI-<sana>.md      -- odam o'qiydigan hisobot
    oquv_materiallari/fizika/audit.json -- to'liq ro'yxat (mashina uchun)

Ishlatish:
    venv/Scripts/python.exe tools/materials/fizika_supurgi.py
    venv/Scripts/python.exe tools/materials/fizika_supurgi.py --hammasi
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FIZIKA = 4

# Generator faqat shu holatdagi savollarni oladi (qollanma.py:279).
# Shuning uchun PDFga tegishli xato va bankdagi xato alohida sanaladi.
PDF_HOLATI = "qc_passed"

HARFLAR = ("A", "B", "C", "D", "E")


# ── Qoidalar ──────────────────────────────────────────────────────────

# 1-shakl:  "... Javob: B" yoki "Javob D."
JAVOB = re.compile(r"Javob\s*[:\-]?\s*([A-E])\b")
# 2-shakl:  "Faqat A da ikkala shart ham bor"
FAQAT = re.compile(r"[Ff]aqat\s+([A-E])\s+(?:variant\w*|da\b|ni\b)")
# 3-shakl:  kalit varianti izohning o'zida rad etilgan
RAD = re.compile(
    r"\b([A-E])(?:\s*(?:va|,)\s*([A-E]))?\s*variant\w*"
    r"[^.]{0,90}?(noto'g'ri|xato|emas|tegishli emas)"
)
# 4-shakl:  "Javob: B) 1000 Vt" -- harfdan keyin matn ham bor
JAVOB_MATN = re.compile(r"Javob\s*[:\-]?\s*([A-E])\s*[)(]\s*([^\n.;]{1,70})")

# Kasr yo'qolgan: `at2 2`, `x−x0 t`, `v0t/2` emas `v0t 2`
KASR_YOQ = re.compile(r"at2\s+2\b|[a-z]0\s*t\b(?!\s*[+\-=])|t2\s*/\s*2[a-z]|\)\s*t\b")
# Funksiya nomi o'rtasidan kesilgan: `β=arc` (arcsin bo'lishi kerak edi)
KESIK = re.compile(r"(?:arc|sin|cos|tg|ctg|log|ln|sqrt|frac)\s*$")

# RAD ETILGAN QOIDA -- anagramma (ikki variant bir xil belgilardan, boshqa
# tartibda). Nazariy jihatdan kasr yo'qolganini ko'rsatishi kerak edi:
# `ES/(Tlπ)` va `T/(ESlπ)` kasrsiz ikkalasi ham "ES T l π" bo'lib qoladi.
# Amalda 645 ta topdi va ko'pi yolg'on: `370; 230` bilan `230; 370` --
# ataylab qo'yilgan turli javoblar, `\tfrac{6v}{5}` bilan `\tfrac{5v}{6}`
# esa to'g'ri yozilgan teskari kasrlar. Shuning uchun ishlatilmaydi.
#
# Haqiqiy ajratuvchi belgi boshqa: tuzilishi yo'qolgan variantlarda
# `$` ham, `\frac` ham YO'Q. Lekin buni ishonchli qoidaga aylantirish
# regexdan kengroq ish talab qiladi -- hozircha ochiq kamchilik.

# Buzuq SI: daraja belgisi tushib qolgan birlik.
#
# Yalang'och `m2`/`m3` qoidaga QO'SHILMAYDI: u `m1 va m2 massalar` dagi
# INDEKSNI ham ushlaydi va yuzlab yolg'on ijobiy beradi. Shuning uchun
# faqat birlik konteksti talab qilinadi -- bo'luvchi belgisi bilan
# (`m/s2`) yoki sondan keyin (`5 m2`).
SI_BUZUQ = re.compile(
    r"\bm/s2\b|\bkm/s2\b|\bsm/s2\b|\bkg/m3\b|\bN/m2\b|\bDj/kg\b"
    r"|\d\s*m2\b|\d\s*m3\b|\d\s*sm2\b|\d\s*sm3\b")


def normal(s: str) -> str:
    """Matnni taqqoslash uchun soddalashtiradi (harfli variantlar uchun)."""
    return re.sub(r"[\s,.'`’]", "", (s or "").lower())


def normal_variant(s: str) -> str:
    """Variantlarni bir-biriga taqqoslash uchun.

    `normal()` dan farqi: vergul va nuqta SAQLANADI. Ular o'zbekcha
    yozuvda o'nlik ajratgich -- olib tashlansa `2,5` bilan `25` bir xil
    ko'rinib qoladi va yuzlab yolg'on "takror variant" chiqadi.
    """
    return re.sub(r"[\s'`’]", "", (s or "").lower())


def harf_zidligi(kalit, variantlar, izoh):
    """Izohdagi javob harfi kalitga zid bo'lsa, sabablarini qaytaradi."""
    topilgan = []

    harflar = JAVOB.findall(izoh)
    zid = [h for h in harflar if h != kalit]
    if zid:
        topilgan.append(("JAVOB_HARFI", zid))

    faqat = [h for h in FAQAT.findall(izoh) if h != kalit]
    if faqat:
        topilgan.append(("FAQAT_HARFI", faqat))

    for m in RAD.finditer(izoh):
        rad_harflar = [h for h in (m.group(1), m.group(2)) if h]
        if kalit in rad_harflar:
            topilgan.append(("KALIT_RAD_ETILGAN", [m.group(0)[:80]]))
            break

    return topilgan


def matn_kalitga_mos(kalit, variantlar, izoh):
    """`Javob: B) 1000 Vt` -- matn kalit variantiga mos kelsa True.

    Bu tuzatish uchun asos EMAS (har biri mustaqil qayta yechiladi),
    faqat tartiblash uchun: matn mos bo'lsa, ehtimol harf eskirgan;
    mos bo'lmasa, fizik shubha kuchliroq.
    """
    m = JAVOB_MATN.search(izoh)
    if not m:
        return None
    matn = normal(m.group(2))
    if not matn:
        return None
    kalit_matni = normal(variantlar.get(kalit, ""))
    return bool(kalit_matni) and kalit_matni.startswith(matn[:40])


def supur(qatorlar):
    xato = defaultdict(list)

    for q in qatorlar:
        qid = q["id"]
        kalit = (q["answer_key"] or "").strip().upper()
        izoh = q["answer_explanation"] or ""
        try:
            variantlar = json.loads(q["options_json"]) if q["options_json"] else {}
        except (json.JSONDecodeError, TypeError):
            xato["VARIANT_JSON_BUZUQ"].append({"id": qid})
            variantlar = {}

        mcq = (q["answer_kind"] or "mcq") == "mcq"

        # ── kalitning o'zi ────────────────────────────────────────────
        if mcq:
            if kalit not in HARFLAR:
                xato["KALIT_YOQ"].append({"id": qid, "kalit": kalit})
            elif variantlar and kalit not in variantlar:
                xato["KALIT_VARIANTDA_YOQ"].append({"id": qid, "kalit": kalit})

            if variantlar:
                matnlar = [normal_variant(v) for v in variantlar.values() if v]
                takror = {t for t, n in Counter(matnlar).items() if n > 1 and t}
                if takror:
                    # Takrorlangan juftlikda KALIT bo'lsa, savolning ikkita
                    # to'g'ri javobi bor -- uni yechib bo'lmaydi. Shunchaki
                    # ikkita chalg'ituvchi bir xil bo'lgani -- yengilroq nuqson.
                    if normal_variant(variantlar.get(kalit, "")) in takror:
                        xato["IKKI_TOGRI_JAVOB"].append({
                            "id": qid, "kalit": kalit,
                            "variantlar": q["options_json"][:160]})
                    else:
                        xato["VARIANT_TAKROR"].append({"id": qid})
                if len(variantlar) < 4:
                    xato["VARIANT_KAM"].append(
                        {"id": qid, "soni": len(variantlar)})

        # ── izoh ──────────────────────────────────────────────────────
        if not izoh.strip():
            xato["IZOH_YOQ"].append({"id": qid})
        elif mcq and kalit in HARFLAR:
            for sabab, tafsilot in harf_zidligi(kalit, variantlar, izoh):
                xato["HARF_ZID"].append({
                    "id": qid,
                    "sabab": sabab,
                    "kalit": kalit,
                    "izohda": tafsilot,
                    "matn_kalitga_mos": matn_kalitga_mos(kalit, variantlar, izoh),
                })

        # ── yozuv sifati ──────────────────────────────────────────────
        butun = " ".join(
            x for x in (q["stem_text"], q["options_json"], izoh) if x)
        if SI_BUZUQ.search(butun):
            xato["SI_BUZUQ"].append({"id": qid})
        if q["options_json"] and KASR_YOQ.search(q["options_json"]):
            xato["KASR_YOQOLGAN"].append(
                {"id": qid, "variantlar": q["options_json"][:160]})
        if any(KESIK.search((v or "").strip()) for v in variantlar.values()):
            xato["KESIK_FUNKSIYA"].append(
                {"id": qid, "variantlar": q["options_json"][:160]})

    return xato


def main() -> int:
    hammasi = "--hammasi" in sys.argv

    ulanish = sqlite3.connect(BAZA)
    ulanish.row_factory = sqlite3.Row
    shart = "" if hammasi else f" AND status = '{PDF_HOLATI}'"
    qatorlar = list(ulanish.execute(
        "SELECT id, stem_text, options_json, answer_key, answer_explanation,"
        "       answer_kind, status, topic_id"
        f"  FROM question_bank_v2 WHERE subject_id = {FIZIKA}{shart}"))

    mavzular = {r[0]: r[1] for r in ulanish.execute(
        f"SELECT id, name_uz_lat FROM topics WHERE subject_id = {FIZIKA}")}
    mavzu_bilan = {q["id"]: q["topic_id"] for q in qatorlar}

    xato = supur(qatorlar)

    # ── hisobot ───────────────────────────────────────────────────────
    qamrov = "butun bank" if hammasi else f"faqat {PDF_HOLATI} (PDFga tushadigan)"
    satrlar = [
        f"# Fizika savol banki — supurgi hisoboti",
        "",
        f"**Sana:** {date.today().isoformat()}  ",
        f"**Qamrov:** {qamrov}  ",
        f"**Tekshirilgan savol:** {len(qatorlar)}",
        "",
        "Bu hisobot faqat XATO RO'YXATI. Hech narsa tuzatilmagan.",
        "",
        "## Xato sinflari",
        "",
        "| Sinf | Soni | Izoh |",
        "|---|---|---|",
    ]
    IZOHLAR = {
        "HARF_ZID": "izohdagi javob harfi kalitga zid",
        "IZOH_YOQ": "yechim matni bo'sh",
        "KALIT_YOQ": "answer_key A-E emas",
        "KALIT_VARIANTDA_YOQ": "kalit variantlar ro'yxatida yo'q",
        "VARIANT_TAKROR": "ikki chalg'ituvchi bir xil",
        "IKKI_TOGRI_JAVOB": "takror juftlikda KALIT bor — yechib bo'lmaydi",
        "VARIANT_KAM": "4 tadan kam variant",
        "VARIANT_JSON_BUZUQ": "options_json o'qilmadi",
        "SI_BUZUQ": "m/s2, kg/m3 — daraja belgisiz",
        "KASR_YOQOLGAN": "importda kasr belgisi yo'qolgan",
        "KESIK_FUNKSIYA": "funksiya nomi kesilgan (arc, sin...)",
    }
    for sinf, ro in sorted(xato.items(), key=lambda x: -len(x[1])):
        satrlar.append(f"| `{sinf}` | {len(ro)} | {IZOHLAR.get(sinf, '')} |")

    # HARF_ZID tafsiloti
    hz = xato.get("HARF_ZID", [])
    if hz:
        sabablar = Counter(x["sabab"] for x in hz)
        mos = Counter(x["matn_kalitga_mos"] for x in hz)
        satrlar += [
            "",
            "## `HARF_ZID` tafsiloti",
            "",
            "Qaysi qoida topgani:",
            "",
            "| Qoida | Soni |",
            "|---|---|",
        ]
        for s, n in sabablar.most_common():
            satrlar.append(f"| `{s}` | {n} |")
        satrlar += [
            "",
            "Izohdagi matn kalit variantiga mosmi (tuzatish asosi EMAS,",
            "faqat tartiblash uchun):",
            "",
            "| Matn kalitga mos | Soni | Ma'nosi |",
            "|---|---|---|",
            f"| ha | {mos.get(True, 0)} | ehtimol faqat harf eskirgan |",
            f"| yo'q | {mos.get(False, 0)} | fizik shubha kuchliroq |",
            f"| aniqlanmadi | {mos.get(None, 0)} | harfdan keyin matn yo'q |",
            "",
            "## Qayta yechish navbati",
            "",
            "Fizik shubhasi kuchliroq bo'lganlar birinchi:",
            "",
            "| # | ID | Mavzu | Kalit | Izohda | Qoida |",
            "|---|---|---|---|---|---|",
        ]
        navbat = sorted(hz, key=lambda x: (x["matn_kalitga_mos"] is not False,
                                           x["id"]))
        for n, x in enumerate(navbat, 1):
            mavzu = mavzular.get(mavzu_bilan.get(x["id"]), "—")
            izohda = ", ".join(str(t) for t in x["izohda"])[:40]
            satrlar.append(
                f"| {n} | {x['id']} | {mavzu} | {x['kalit']} | {izohda} "
                f"| `{x['sabab']}` |")

    belgi = "BANK" if hammasi else "PDF"
    hisobot = (ILDIZ / "docs"
               / f"FIZIKA-SUPURGI-{belgi}-{date.today().isoformat()}.md")
    hisobot.write_text("\n".join(satrlar) + "\n", encoding="utf-8")

    audit = (ILDIZ / "oquv_materiallari" / "fizika"
             / f"audit-{belgi.lower()}.json")
    audit.write_text(json.dumps({
        "sana": date.today().isoformat(),
        "qamrov": qamrov,
        "tekshirilgan": len(qatorlar),
        "xatolar": {k: v for k, v in xato.items()},
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Tekshirildi: {len(qatorlar)} savol ({qamrov})")
    for sinf, ro in sorted(xato.items(), key=lambda x: -len(x[1])):
        print(f"  {sinf:24s} {len(ro):5d}")
    print(f"\nHisobot: {hisobot}")
    print(f"Audit:   {audit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
