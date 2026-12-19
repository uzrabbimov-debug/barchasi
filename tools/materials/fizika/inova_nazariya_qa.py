"""THEORY QA — nazariya blokini tekshiradi.

Nazariya matni UZZEHN tomonidan yoziladi (INOVAda nazariy matn yo'q),
lekin QAMROVI manbadan chiqadi: har formula, har birlik va har
tushuncha `source_map` da savol raqami bilan ko'rsatilgan bo'lishi
kerak. Ko'rsatilmagan narsa — to'qilgan narsa.

Bosqichlar: SOURCE_FIDELITY, FORMULA_FIDELITY, UNIT_QA, LANGUAGE_QA,
LAYOUT_QA, QUESTION_LEAKAGE_QA, SOURCE_HIDING_QA.

Ishlatish:  python tools/materials/fizika/inova_nazariya_qa.py 10
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"

# Nazariya holatlari. Agent `APPROVED` qo'ya olmaydi — u mutaxassis
# qarori (14-band).
HOLATLAR = ["NAZARIYA_KUTILMOQDA", "THEORY_DRAFT", "THEORY_AUTO_QA_PASS",
            "HUMAN_PHYSICS_REVIEW_PASS", "LANGUAGE_REVIEW_PASS",
            "FINAL_QA_PASS", "THEORY_APPROVED", "WORKBOOK_READY"]
# Agent avtomatik ravishda faqat shu ikki holatgacha bora oladi (39-band).
AGENT_QOYADIGAN = {"THEORY_DRAFT", "THEORY_AUTO_QA_PASS"}
# Insonning imzosi shart bo'lgan holatlar.
INSON_HOLATLARI = {"HUMAN_PHYSICS_REVIEW_PASS", "LANGUAGE_REVIEW_PASS",
                   "FINAL_QA_PASS", "THEORY_APPROVED", "WORKBOOK_READY"}
# Mutaxassis qo'yishi mumkin bo'lgan topilma statuslari.
TOPILMA_STATUSLARI = {"OCHIQ", "EXPERT_APPROVED", "EXPERT_CHANGED",
                      "SOURCE_SCOPE_ISSUE", "LANGUAGE_FIX", "PHYSICS_FIX",
                      "LEAKAGE_RISK"}
TOPILMA_TURLARI = TOPILMA_STATUSLARI - {"OCHIQ", "EXPERT_APPROVED",
                                        "EXPERT_CHANGED"}
# Yopilgan topilma imzosiz bo'lmasin — aks holda uni agent yopgan bo'ladi.
YOPILGAN = TOPILMA_STATUSLARI - {"OCHIQ"}
# Nazariya shu holatlarga faqat barcha topilma yopilgach o'tadi.
IMZO_TALAB = {"THEORY_APPROVED", "WORKBOOK_READY", "FINAL_QA_PASS"}

# Dalil turi: manbada bevosita yozilganmi yoki undan chiqarilganmi.
# Ikkalasi aralashtirilmaydi (2- va 48-bandlar).
DALIL_TURLARI = {"DIRECT_FROM_SOURCE", "DERIVED_FROM_SOURCE"}
# Metadata majburiy maydonlari (2-band).
METADATA_TALABI = {
    "theory_author": "UZZEHN",
    "content_origin": "UZZEHN_DERIVED",
    "evidence_source": "INOVA",
    "coverage_source": "INOVA_QUESTIONS",
    "source_map_required": True,
    "auto_publish": False,
}
# Qamrovdan chiqqan elementni belgilash sabablari (16-band).
CHEGARA_SABABLARI = {"OMITTED_FOR_LEAKAGE", "OUT_OF_SOURCE_SCOPE"}

# Kontent qarori — loyiha egasi tomonidan. Bu MUTAXASSIS IMZOSI EMAS:
# topilma baribir `status` OCHIQ holida qoladi va publish gate'ni
# yopiq tutadi. Ikkalasi ataylab alohida maydonda.
KONTENT_QARORLARI = {"RESOLVED", "FIX_REQUIRED",
                     "RESOLVED_PENDING_HUMAN_SIGNATURE"}

# Manbada berilmagan tashqi konversiya koeffitsienti (14-band).
# «3,6 ga bo'ling», «60 ga bo'linadi» kabi qoidalar taqiqlanadi.
TASHQI_KONVERSIYA = re.compile(
    r"(3[.,]6|60|1000|100)\s*(ga\s*)?(bo['‘’]l|ko['‘’]payt|"
    r"karrali|marta)",
    re.IGNORECASE,
)

# Nazariyada uchrashi mumkin bo'lgan birliklar — hammasi manbada bor.
BIRLIK = re.compile(r"\b(m/s|rad/s|ayl/s|ayl/min|Hz|km/h|cm|km|m|s)\b")
# LaTeX buyrug'i sifatida yozilishi shart bo'lgan belgilar. Matnda
# xom `fi`, `w`, `v` bilan almashtirilgan bo'lsa — xato.
YUNON_BUYRUQ = {"nu": "ν", "omega": "ω", "varphi": "φ", "pi": "π",
                "alpha": "α"}
# Nazariyada ko'rinmasligi kerak bo'lgan manba izlari.
MANBA_IZI = ["INOVA", "Innova", "Sardor Berdiyev", "to'plam", ".pdf",
             "source_map", "savoldan olingan"]

# Namuna practice savoliga qanchalik o'xshasa leakage. Ikkalasida ham
# uchraydigan «xos» sonlar (ikki xonali yoki kasr) shu chegaradan
# ko'p bo'lsa — namuna savolning nusxasi.
XOS_SON = re.compile(r"\d+[.,]\d+|\d{2,}")
LEAKAGE_CHEGARA = 2


def _matn(qism) -> str:
    """Ichma-ich ro'yxat/lug'atdagi barcha matnni bitta satrga yig'adi."""
    if isinstance(qism, str):
        return qism
    if isinstance(qism, dict):
        return " ".join(_matn(v) for v in qism.values())
    if isinstance(qism, (list, tuple)):
        return " ".join(_matn(v) for v in qism)
    return ""


def tekshir(raqam: int) -> dict:
    fayl = FIZIKA / "nazariya" / f"{raqam:03d}.json"
    hisobot: dict[str, list[str]] = {
        "SOURCE_FIDELITY": [], "EVIDENCE_QA": [], "FORMULA_FIDELITY": [],
        "UNIT_QA": [], "LANGUAGE_QA": [], "LAYOUT_QA": [],
        "QUESTION_LEAKAGE_QA": [], "SOURCE_HIDING_QA": [],
        "HUMAN_REVIEW_GATE": [],
    }
    if not fayl.exists():
        hisobot["SOURCE_FIDELITY"].append("nazariya fayli yo'q")
        return hisobot

    naz = json.loads(fayl.read_text(encoding="utf-8"))
    asl = json.loads(
        (FIZIKA / "asl" / f"{raqam:03d}" / "asl.json").read_text(encoding="utf-8"))
    xarita = naz.get("source_map") or {}

    # SOURCE_FIDELITY — xarita to'liq va manba nomlari to'g'rimi.
    for kalit in ("topic_id", "topic_name", "source_pages", "source_blocks",
                  "source_formulas", "source_concepts", "source_units"):
        if not xarita.get(kalit):
            hisobot["SOURCE_FIDELITY"].append(f"source_map da `{kalit}` yo'q")
    if xarita.get("topic_name") != asl["mavzu"]:
        hisobot["SOURCE_FIDELITY"].append(
            f"source_map dagi nom mos emas: {xarita.get('topic_name')!r} "
            f"!= {asl['mavzu']!r}")
    if xarita.get("source_pages") != asl["betlar"]:
        hisobot["SOURCE_FIDELITY"].append(
            f"source_map dagi betlar mos emas: {xarita.get('source_pages')} "
            f"!= {asl['betlar']}")
    if naz.get("source_type") != "UZZEHN":
        hisobot["SOURCE_FIDELITY"].append(
            "source_type `UZZEHN` bo'lishi shart — nazariya matni "
            "INOVAdan olinmagan")
    # Holat: agent faqat AGENT_QOYADIGAN gacha chiqara oladi. Inson
    # holatini QA rad etmaydi — lekin uni IMZO tasdiqlashi shart, aks
    # holda uni agent yozib qo'ygan bo'ladi (37-band).
    holat = naz.get("holat")
    if holat not in HOLATLAR:
        hisobot["SOURCE_FIDELITY"].append(f"noma'lum holat: {holat}")
    elif holat in INSON_HOLATLARI and not imzolangan(naz):
        hisobot["SOURCE_FIDELITY"].append(
            f"holat `{holat}` qo'yilgan, lekin review registrida imzosiz "
            "topilma bor — bu holatni agent qo'ya olmaydi")

    # FORMULA_FIDELITY — nazariyadagi har formula manbada bormi.
    savol_matni = " ".join(s["matn"] for s in asl["savollar"])
    for formula in naz.get("formulalar", []):
        belgilar = set(re.findall(r"\\([a-zA-Z]+)", formula))
        yunon = {YUNON_BUYRUQ[b] for b in belgilar if b in YUNON_BUYRUQ}
        # Formulaning yunon belgilari manba savollarida uchrashi shart.
        for harf in yunon:
            asl_harf = {"ν": "𝜈ν", "ω": "𝜔ω", "φ": "𝜑φ", "π": "𝜋π",
                        "α": "𝛼α"}[harf]
            if not any(h in savol_matni for h in asl_harf):
                hisobot["FORMULA_FIDELITY"].append(
                    f"`{formula}` dagi `{harf}` manba savollarida yo'q")
    if not xarita.get("source_formulas"):
        hisobot["FORMULA_FIDELITY"].append("source_formulas ro'yxati bo'sh")

    # UNIT_QA — nazariyadagi birlik manbada ishlatilganmi.
    manba_birliklari = set(xarita.get("source_units", {}))
    for belgi, mano, birlik in naz.get("belgilar", []):
        for b in [q.strip() for q in birlik.split(",")]:
            if b and b not in manba_birliklari:
                hisobot["UNIT_QA"].append(
                    f"`{b}` birligi source_map da ko'rsatilmagan")

    # O'quvchiga chiqadigan matn: ichki maydonlar (izoh, source_map,
    # holat) PDFga tushmaydi, shuning uchun tekshiruvdan chiqariladi.
    ICHKI = {"source_map", "izoh", "source_type", "holat", "metadata",
             "dalillar", "review", "review_izoh"}
    matn = _matn({k: v for k, v in naz.items() if k not in ICHKI})

    # LANGUAGE_QA — noto'g'ri transliteratsiya qaytmasin.
    for buzuq, izoh in ((r"\bfi\b", "`fi` — φ o'rniga"),
                        (r"\bw\b", "`w` — ω o'rniga"),
                        (r"\d\s*O\b", "`O` — gradus o'rniga")):
        if re.search(buzuq, matn):
            hisobot["LANGUAGE_QA"].append(f"buzuq belgi: {izoh}")
    # Yunon harflari matnda LaTeX buyrug'i sifatida yozilsin.
    for harf in "νωφπα":
        if harf in matn:
            hisobot["LANGUAGE_QA"].append(
                f"`{harf}` xom Unicode bilan yozilgan — LaTeX buyrug'i kerak")

    # LAYOUT_QA — hajm chegarasi (3-band: 1-3 A4 bet).
    uzunlik = len(matn)
    if uzunlik > 7000:
        hisobot["LAYOUT_QA"].append(
            f"nazariya juda uzun ({uzunlik} belgi) — matn devori")
    if len(naz.get("namunalar", [])) > 3:
        hisobot["LAYOUT_QA"].append("3 tadan ko'p namuna (8-band)")

    # QUESTION_LEAKAGE_QA — namuna practice savolining nusxasi bo'lmasin.
    for tartib, namuna in enumerate(naz.get("namunalar", []), start=1):
        nam_sonlar = set(XOS_SON.findall(namuna["shart"]))
        for savol in asl["savollar"]:
            umumiy = nam_sonlar & set(XOS_SON.findall(savol["matn"]))
            if len(umumiy) >= LEAKAGE_CHEGARA:
                hisobot["QUESTION_LEAKAGE_QA"].append(
                    f"{tartib}-namuna {savol['raqam']}-savolga juda yaqin: "
                    f"umumiy sonlar {sorted(umumiy)}")

    # SOURCE_HIDING_QA — manba izlari nazariya matnida qolmasin.
    for iz in MANBA_IZI:
        if iz.lower() in matn.lower():
            hisobot["SOURCE_HIDING_QA"].append(f"manba izi: {iz}")

    # LANGUAGE_QA — manbada berilmagan konversiya koeffitsienti (14-band).
    mos = TASHQI_KONVERSIYA.search(matn)
    if mos:
        hisobot["LANGUAGE_QA"].append(
            f"tashqi konversiya qoidasi: `{mos.group(0)}` — manbada bunday "
            "koeffitsient berilmagan, faqat «birliklarni moslang» mumkin")

    # EVIDENCE_QA — har da'vo dalil bilan va turi ajratilgan bo'lsin.
    hisobot["EVIDENCE_QA"] += dalil_holati(naz)

    hisobot["HUMAN_REVIEW_GATE"] += review_holati(naz)
    return hisobot


def dalil_holati(naz: dict) -> list[str]:
    """Metadata, dalillar va qamrov chegaralarini tekshiradi."""
    xatolar = []
    metadata = naz.get("metadata") or {}
    for kalit, kutilgan in METADATA_TALABI.items():
        if metadata.get(kalit) != kutilgan:
            xatolar.append(
                f"metadata.{kalit} `{metadata.get(kalit)}` — `{kutilgan}` kutilgan")

    dalillar = naz.get("dalillar") or []
    if not dalillar:
        xatolar.append("`dalillar` ro'yxati bo'sh — har da'vo manbaga bog'lansin")
    korilgan = set()
    for dalil in dalillar:
        nomer = dalil.get("id", "?")
        if nomer in korilgan:
            xatolar.append(f"{nomer}: takroriy id")
        korilgan.add(nomer)
        if dalil.get("evidence_type") not in DALIL_TURLARI:
            xatolar.append(
                f"{nomer}: evidence_type `{dalil.get('evidence_type')}` "
                "noto'g'ri — DIRECT_FROM_SOURCE yoki DERIVED_FROM_SOURCE")
        if not dalil.get("manba"):
            xatolar.append(f"{nomer}: manba ko'rsatilmagan")

    for chegara in (naz.get("source_map") or {}).get("source_boundaries", []):
        if chegara.get("sabab") not in CHEGARA_SABABLARI:
            xatolar.append(
                f"qamrov chegarasi `{chegara.get('nima')}`: sabab "
                f"`{chegara.get('sabab')}` noto'g'ri")
    return xatolar


def imzolangan(naz: dict) -> bool:
    """Review registrining hamma topilmasi mutaxassis imzosi bilan yopilganmi."""
    topilmalar = naz.get("review") or []
    return bool(topilmalar) and all(
        t.get("status") != "OCHIQ" and t.get("reviewer") and t.get("date")
        for t in topilmalar)


def review_holati(naz: dict) -> list[str]:
    """Human review registrini tekshiradi.

    Topilmani agent yopa olmaydi: statusi `OCHIQ` dan boshqa bo'lgan
    har topilmada mutaxassis ismi va sanasi turishi shart. Ochiq
    topilma qolgan bo'lsa nazariya THEORY_APPROVED ga o'tmaydi.
    """
    xatolar = []
    topilmalar = naz.get("review") or []
    ochiq = []
    for topilma in topilmalar:
        nomer = topilma.get("id", "?")
        status = topilma.get("status")
        if status not in TOPILMA_STATUSLARI:
            xatolar.append(f"{nomer}: noma'lum status `{status}`")
            continue
        if topilma.get("type") not in TOPILMA_TURLARI:
            xatolar.append(f"{nomer}: noma'lum topilma turi `{topilma.get('type')}`")
        for maydon in ("description", "old_text", "proposed_text"):
            if not topilma.get(maydon):
                xatolar.append(f"{nomer}: `{maydon}` bo'sh (36-band)")
        # Kontent qarori mutaxassis imzosidan alohida hisoblanadi.
        qaror = topilma.get("content_decision")
        if qaror not in KONTENT_QARORLARI:
            xatolar.append(f"{nomer}: noma'lum content_decision `{qaror}`")
        elif qaror == "FIX_REQUIRED" and not topilma.get("content_applied"):
            xatolar.append(
                f"{nomer}: `FIX_REQUIRED`, lekin tuzatish qo'llanmagan "
                "(content_applied=false)")
        if status == "OCHIQ":
            ochiq.append(nomer)
            continue
        if not (topilma.get("reviewer") and topilma.get("date")):
            xatolar.append(
                f"{nomer}: `{status}` qo'yilgan, lekin mutaxassis imzosi yo'q "
                "— bu statusni agent qo'ya olmaydi")

    holat = naz.get("holat")
    if holat in IMZO_TALAB and ochiq:
        xatolar.append(
            f"holat `{holat}`, lekin ochiq topilma bor: {', '.join(ochiq)}")
    if holat in IMZO_TALAB and not topilmalar:
        xatolar.append(f"holat `{holat}`, lekin human review registri bo'sh")
    return xatolar


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    natija = tekshir(int(sys.argv[1]))
    jami = 0
    for bosqich, xatolar in natija.items():
        print(f"{bosqich:22} {'PASS' if not xatolar else f'FAIL ({len(xatolar)})'}")
        for xato in xatolar[:8]:
            print(f"    - {xato}")
        jami += len(xatolar)
    print(f"\nJami xato: {jami}")
