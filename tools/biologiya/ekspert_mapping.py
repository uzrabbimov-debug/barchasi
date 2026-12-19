# -*- coding: utf-8 -*-
"""Ekspert mapping varaqasi va VERIFIED seed ro'yxati.

MAQSAD
nmt02 ning 30 savoli — biologiya uchun birinchi tasdiqlangan urug'
(seed). Ular avtomatik ravishda qismiy mavzuga BIRIKTIRILMAYDI.
Bu skript ekspert uchun ish varag'i tayyorlaydi: har savol uchun
mashina taklifi va uning yonida ekspert to'ldiradigan bo'sh ustunlar.

TAKLIF — DALIL EMAS
`suggested_*` ustunlari `mapping_status = AUTO_SUGGESTION` bilan
keladi. Ekspert tasdiqlamaguncha ular kanonik mapping bo'lmaydi va
hech qayerda `taxonomy_id` sifatida ishlatilmaydi.

TAKLIF QANDAY HISOBLANADI
  Bo'lim/mavzu/qismiy mavzu — savol matnining (savol + izoh, «Manba:»
  qismisiz) BIO_MS_TAXONOMY_V1 tugun nomlari bilan o'zak darajasidagi
  kesishuvi. Eng yaxshi qismiy mavzu tanlanadi, uning otalari
  bo'lim va mavzuni beradi.
  Mahorat — qoidaga asoslangan: matnda «rasmda» bo'lsa rasm tahlili,
  «jadval» bo'lsa jadval tahlili va hokazo. AI taxmini emas.

CHIQISH
  `Biology_Expert_Mapping.xlsx`        ekspert ish varag'i (30 qator)
  `Biology_Verified_Question_Seed.xlsx` seed va uning tekshiruv
                                        o'lchamlari

    venv/Scripts/python.exe tools/biologiya/ekspert_mapping.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ILDIZ))

FAN = ILDIZ / "fanlar" / "biologiya"
TAKSONOMIYA = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
MUNDARIJA = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
MOCK = FAN / "04_mock" / "_mock_savollar.json"

CHIQISH_MAP = FAN / "Biology_Expert_Mapping.xlsx"
CHIQISH_SEED = FAN / "Biology_Verified_Question_Seed.xlsx"

# Taklif shu balldan past bo'lsa umuman ko'rsatilmaydi: past ballli
# taklif ekspertni chalg'itadi.
TAKLIF_CHEGARA = 0.20

# Mahorat taklifi uchun kalit so'zlar. Tartib muhim — birinchi mos
# kelgani olinadi, shuning uchun aniqrog'i yuqorida turadi.
MAHORAT_QOIDA = [
    ("genetik_masala", r"duragay|irsiylan|genotip|fenotip|allel|"
                       r"gomozigota|geterozigota|chatish"),
    ("hisoblash", r"\bnecha\b|sonini aniqlang|hisoblang|foiz|%|"
                  r"molekula(lar)? soni|miqdorini"),
    ("rasm_tahlil", r"rasmda|diagramma|sxema|tasvirlangan"),
    ("jadval_tahlil", r"jadval"),
    ("grafik_tahlil", r"grafik|chizi[qg]"),
    ("tajriba", r"tajriba|laboratoriya"),
    ("ketma_ketlik", r"ketma-ketlik|bosqichlar(i|ini)? tartib"),
    ("taqqoslash", r"umumiy xususiyat|farqi|o‘xshash|taqqosla"),
    ("klassifikatsiya", r"guruh|sinf|turkum|oila|tipi(ga)? mansub"),
    ("sabab_oqibat", r"sabab|natijasida|ta’sirida"),
    ("tuzilish_funksiya", r"vazifasi|funksiya"),
    ("tuzilish", r"tuzilish|qismi|organoid"),
    ("jarayon", r"jarayon|almashinuv|sintez"),
    ("termin", r"atama|tushuncha|deb ataladi|nomini"),
]

SINF = re.compile(r"(\d{1,2})\s*[-–]\s*sinf", re.IGNORECASE)
MANBA_QISM = re.compile(r"Manba\s*:.*$", re.DOTALL)
TOGRI_JAVOB = re.compile(r"To[‘'`]g[‘'`]ri\s+javob\s*:.*$", re.DOTALL)

OZAK = 5
SHOVQIN = {"asosl", "haqid", "umumi", "hayot", "qonun", "topsh", "daraj",
           "biolo", "uning", "ularn", "quyid", "beril", "aniql", "to‘g‘",
           "javob", "qaysi", "bo‘li", "uchun", "hamda", "mumki"}


def _kalitlar(matn: str) -> set[str]:
    matn = matn.lower()
    for x in ("‘", "’", "ʻ", "`"):
        matn = matn.replace(x, "'")
    return {s[:OZAK] for s in re.findall(r"[a-zа-я']{4,}", matn)} - SHOVQIN


def _savol_matni(s: dict) -> str:
    """Savol + izoh. «To'g'ri javob» va «Manba» qismlari kesiladi."""
    matn = MANBA_QISM.sub("", s["matn_toliq"])
    return TOGRI_JAVOB.sub("", matn)


def _taklif(matn: str, tugunlar: list[dict]) -> tuple[dict | None, float]:
    """Eng mos qismiy mavzu va ball."""
    kalit = _kalitlar(matn)
    if not kalit:
        return None, 0.0
    eng, eng_ball = None, 0.0
    for t in tugunlar:
        if t["daraja"] != "qismiy":
            continue
        k = _kalitlar(t["nom"])
        if len(k) < 2:
            continue
        # Yo'naltirilgan: qismiy mavzu so'zlarining qanchasi savolda bor
        ball = len(k & kalit) / len(k)
        if ball > eng_ball:
            eng, eng_ball = t, ball
    return (eng, eng_ball) if eng_ball >= TAKLIF_CHEGARA else (None, eng_ball)


def _mahorat(matn: str, rasm: bool) -> str:
    past = matn.lower()
    for kod, naqsh in MAHORAT_QOIDA:
        if re.search(naqsh, past):
            return kod
    return "rasm_tahlil" if rasm else "termin"


def _darsliklar() -> tuple[dict[int, list[str]], set[int]]:
    """(sinf -> darslik fayllari, matn qatlami bor sinflar).

    Fayl bor bo'lishi va uni O'QIB BO'LISHI — ikki xil narsa.
    6-sinf darsligi bizda bor, lekin u skan: mundarija ajratilmaydi,
    demak bet darajasidagi tekshiruv hozircha mumkin emas.
    """
    natija: dict[int, list[str]] = {}
    for yol in sorted((FAN / "01_pdf").glob("drs*.pdf")):
        m = re.match(r"drs(\d{2})", yol.stem)
        if m:
            natija.setdefault(int(m.group(1)), []).append(yol.name)

    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    matnli = set()
    for b in mund:
        m = re.match(r"drs(\d{2})", b["darslik"])
        if m:
            matnli.add(int(m.group(1)))
    return natija, matnli


def _havolalar(s: dict) -> list[tuple[int | None, str]]:
    """Savolda ko'rsatilgan darsliklar: (sinf, nom)."""
    if not s["darslik_manbasi"]:
        return []
    natija = []
    for qism in re.split(r"(?<=\.)\s+(?=[A-ZА-Я]\.\s)", s["darslik_manbasi"]):
        qism = re.sub(r"\s+\d{1,3}\s*$", "", qism.strip())
        if not qism:
            continue
        m = SINF.search(qism)
        natija.append((int(m.group(1)) if m else None, qism))
    return natija


def qur() -> tuple[Path, Path]:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    taks = json.loads(TAKSONOMIYA.read_text(encoding="utf-8"))
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    tugunlar = taks["tugunlar"]
    tugun_id = {t["id"]: t for t in tugunlar}
    bor_sinf, matnli_sinf = _darsliklar()

    kalitli = [s for s in mock if s["togri_javob"]]

    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="1F6F43")
    ekspert_fon = PatternFill("solid", fgColor="BF8F00")
    ogoh = PatternFill("solid", fgColor="FFF2CC")

    def jadval(ws, ustunlar, kengliklar, ekspert=()):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font = sarlavha
            k.fill = ekspert_fon if k.value in ekspert else fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for i, w in enumerate(kengliklar):
            harf = chr(ord("A") + i) if i < 26 else "A" + chr(ord("A") + i - 26)
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "E2"

    # ---------------- Expert mapping ----------------
    wb = Workbook()
    ws = wb.active
    ws.title = "Expert_Mapping"
    ekspert_ustun = {"expert_section", "expert_topic", "expert_subtopic",
                     "expert_skill", "mapping_status", "confidence",
                     "reviewed_by", "reviewed_at", "note"}
    jadval(ws, ["question_id", "source_file", "source_question_no",
                "question_preview", "correct_answer",
                "suggested_section", "suggested_topic", "suggested_subtopic",
                "suggested_skill",
                "expert_section", "expert_topic", "expert_subtopic",
                "expert_skill",
                "grade", "textbook", "page",
                "mapping_status", "suggestion_score", "confidence",
                "reviewed_by", "reviewed_at", "note"],
           [14, 12, 10, 60, 9, 26, 30, 40, 18, 26, 30, 40, 18, 8, 46, 8,
            20, 16, 11, 13, 13, 44],
           ekspert_ustun)

    qatorlar = []
    for s in kalitli:
        qid = f"NMT02-Q{s['raqam']:02d}"
        matn = _savol_matni(s)
        tak, ball = _taklif(matn, tugunlar)
        mavzu = tugun_id.get(tak["ota"]) if tak else None
        bolim = tugun_id.get(mavzu["ota"]) if mavzu else None
        havola = _havolalar(s)
        sinflar = sorted({g for g, _ in havola if g})
        yoq = [g for g in sinflar if g not in bor_sinf]
        skan = [g for g in sinflar if g in bor_sinf and g not in matnli_sinf]
        holat = "AUTO_SUGGESTION" if tak else "TAKLIF_YO'Q"
        izoh = []
        if not tak:
            izoh.append("matn taksonomiya nomlari bilan kesishmadi")
        if yoq:
            izoh.append(f"SOURCE_INCOMPLETE: {yoq}-sinf darsligi yo'q")
        if skan:
            izoh.append(f"OCR kerak: {skan}-sinf darsligi skan, "
                        f"bet tekshirib bo'lmaydi")
        qatorlar.append({
            "qid": qid, "s": s, "tak": tak, "ball": ball, "mavzu": mavzu,
            "bolim": bolim, "havola": havola, "sinflar": sinflar,
            "yoq": yoq, "skan": skan, "holat": holat, "izoh": izoh,
            "mahorat": _mahorat(matn, s["rasm_yoki_jadval"]),
        })
        ws.append([qid, s["manba_fayl"], s["raqam"], s["matn_boshi"][:120],
                   s["togri_javob"],
                   bolim["nom"] if bolim else None,
                   mavzu["nom"] if mavzu else None,
                   tak["nom"] if tak else None,
                   _mahorat(matn, s["rasm_yoki_jadval"]),
                   None, None, None, None,
                   ", ".join(str(g) for g in sinflar) or None,
                   "; ".join(n for _, n in havola) or None, None,
                   holat, round(ball, 2), None, None, None,
                   "; ".join(izoh)])
        if holat != "AUTO_SUGGESTION" or yoq or skan:
            for k in ws[ws.max_row]:
                k.fill = ogoh

    # Ekspert uchun ruxsat etilgan qiymatlar
    ws2 = wb.create_sheet("Ruxsat_etilgan_qiymatlar")
    jadval(ws2, ["Ustun", "Ruxsat etilgan qiymat", "Izoh"], [22, 30, 62])
    for q, izoh in [
        ("✅ EXPERT_CONFIRMED", "taklif to'g'ri, tasdiqlandi"),
        ("✏️ EXPERT_CORRECTED", "ekspert boshqa tugunni ko'rsatdi"),
        ("⚠️ AMBIGUOUS", "noaniq — ikki mavzuga tegishli"),
        ("🚫 NOT_MAPPABLE", "taksonomiyada mos tugun yo'q"),
    ]:
        ws2.append(["mapping_status", q, izoh])
    ws2.append(["confidence", "0.0 - 1.0", "ekspertning o'z ishonchi"])
    ws2.append(["reviewed_by", "ism / login", "kim tasdiqladi"])
    ws2.append(["reviewed_at", "YYYY-MM-DD", "qachon"])
    ws2.append([])
    ws2.append([None, "Mahorat (skill) kodlari:"])
    from bot.models_oquv import KOMPETENSIYA_NOMI  # noqa: E402
    for kod, nom in KOMPETENSIYA_NOMI.items():
        ws2.append(["expert_skill", kod, nom])

    wb.save(CHIQISH_MAP)

    # ---------------- Verified seed ----------------
    wb = Workbook()
    ws = wb.active
    ws.title = "Verified_Seed"
    jadval(ws, ["question_id", "source_file", "source_question_no",
                "question_preview", "correct_answer", "question_type",
                "has_image", "textbook_citation", "grade",
                "question_verified", "answer_key_verified",
                "taxonomy_verified", "textbook_source_verified",
                "status", "bank_eligible", "note"],
           [14, 12, 10, 56, 9, 12, 10, 46, 8, 15, 17, 15, 20, 20, 13, 40])

    toliq = qisman = 0
    for q in qatorlar:
        s = q["s"]
        # Manba to'liq = darslik bor VA uni bet darajasida tekshirish
        # mumkin (matn qatlami bor). Skan darslik bilan bet tasdig'i
        # hozircha imkonsiz.
        bor = bool(q["sinflar"]) and not q["yoq"]
        manba_toliq = bor and not q["skan"]
        if not bor:
            holat = "SOURCE_INCOMPLETE"
        elif q["skan"]:
            holat = "SOURCE_OCR_KERAK"
        else:
            holat = "VERIFIED_OFFICIAL"
        if manba_toliq:
            toliq += 1
        else:
            qisman += 1
        izoh = []
        if q["yoq"]:
            izoh.append(f"{q['yoq']}-sinf darsligi yo'q")
        if q["skan"]:
            izoh.append(f"{q['skan']}-sinf darsligi skan — OCR kerak")
        if not q["sinflar"]:
            izoh.append("havolada sinf ko'rsatilmagan")
        izoh.append("taksonomiyaga bog'lanmagan — ekspert kutilmoqda")
        ws.append([q["qid"], s["manba_fayl"], s["raqam"],
                   s["matn_boshi"][:120], s["togri_javob"], s["turi"],
                   "ha" if s["rasm_yoki_jadval"] else "yo'q",
                   "; ".join(n for _, n in q["havola"]) or None,
                   ", ".join(str(g) for g in q["sinflar"]) or None,
                   True, True, False, manba_toliq, holat,
                   # Bankka kirish uchun taksonomiya tasdig'i ham shart
                   False, "; ".join(izoh)])
        if not manba_toliq:
            for k in ws[ws.max_row]:
                k.fill = ogoh

    ws2 = wb.create_sheet("Xulosa")
    jadval(ws2, ["Ko'rsatkich", "Qiymat", "Izoh"], [42, 10, 66])
    for k, v, izoh in [
        ("Seed savol (javob kaliti bor)", len(kalitli), "nmt02"),
        ("SOURCE_COMPLETE", toliq,
         "darslik bor va matn qatlami bilan o'qiladi"),
        ("SOURCE_OCR_KERAK / INCOMPLETE", qisman,
         "savol saqlanadi, o'chirilmaydi"),
        ("Taksonomiyaga bog'langan", 0, "ekspert mapping kutilmoqda"),
        ("Bankka kirishga tayyor", 0,
         "bank_eligible = taxonomy_verified AND textbook_source_verified"),
        ("nmt01 (kaliti yo'q)", len(mock) - len(kalitli),
         "INVENTAR_ONLY — bankka kiritilmaydi"),
    ]:
        ws2.append([k, v, izoh])

    wb.save(CHIQISH_SEED)
    return CHIQISH_MAP, CHIQISH_SEED


def main() -> int:
    from openpyxl import load_workbook

    for yol in qur():
        print(f"Yozildi: {yol.relative_to(ILDIZ)}")
        for ws in load_workbook(yol):
            print(f"   {ws.title:26s} {ws.max_row - 1:3d} qator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
