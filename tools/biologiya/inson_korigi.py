# -*- coding: utf-8 -*-
"""Inson biologiya eksperti to'ldiradigan ish daftari.

Bu skript QAROR QABUL QILMAYDI. U faqat ekspertga kerak bo'lgan
hamma narsani bitta faylga yig'adi va bo'sh kataklar qoldiradi:

    Ko'rsatma            ekspertga topshiriq matni
    Review_30            30 savol — taxonomiya mapping ko'rigi
    OCR_Verify_6sinf     6-sinf 7 savoli — OCR_DRAFT -> VERIFIED_TEXT
    Image_Review         rasmga bog'liq 3 savol — MATCH / NOT_MATCH
    TCR                  taksonomiya bo'shlig'i bo'yicha qaror
    SCR                  mahorat modeli bo'shlig'i bo'yicha so'rov
    Disagreement_Review  ikki ekspert kelishmagan holatlar
    Yoriqnoma            to'ldirish qoidalari

Ikkinchi ekspert uchun ALOHIDA fayl chiqadi
(`Biology_Second_Expert.xlsx`) — u birinchi ekspert qarorini
ko'rmasligi kerak.

MASHINA BALLI HAQIDA
Ustun nomi `machine_similarity_score`. U «confidence» ham,
«correctness» ham EMAS: 1.00 ball olgan 5 taklifdan 4 tasi xato
chiqqan. Shuning uchun ustun sarlavhasida ham shu ogohlantirish
turadi va ball bo'yicha saralash tavsiya etilmaydi.

    venv/Scripts/python.exe tools/biologiya/inson_korigi.py
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "Biology_Human_Review.xlsx"

STATUS = ["APPROVED", "CHANGED", "UNCERTAIN", "TAXONOMY_GAP",
          "SOURCE_REVIEW_REQUIRED"]
RASM_QAROR = ["MATCH", "NOT_MATCH", "UNCERTAIN"]
ISHONCH = ["HIGH", "MEDIUM", "LOW"]

# Ikkinchi ekspert namunasi: tasodifiy emas, ataylab tanlangan —
# 3 ta LOW ishonchli, 3 ta mashina bilan kelishmagan, 2 ta rasmli,
# 2 ta OCR_DRAFT manbali savol.
IKKINCHI_EKSPERT = ["NMT02-Q03", "NMT02-Q29", "NMT02-Q30",
                    "NMT02-Q07", "NMT02-Q14", "NMT02-Q21",
                    "NMT02-Q01", "NMT02-Q25",
                    "NMT02-Q15", "NMT02-Q16"]

SARLAVHA_FON = "264478"
TOLDIR_FON = "FFF2CC"      # inson to'ldiradigan kataklar
OGOH_FON = "FFC7CE"


def _jadval(ws, ustunlar, kengliklar, izohlar=None):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    ws.append(ustunlar)
    for k in ws[1]:
        k.font = Font(bold=True, color="FFFFFF")
        k.fill = PatternFill("solid", fgColor=SARLAVHA_FON)
        k.alignment = Alignment(vertical="center", wrap_text=True)
    for i, w in enumerate(kengliklar, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = "A2"
    for ust, matn in (izohlar or {}).items():
        ws.cell(1, ust).comment = _izoh(matn)


def _izoh(matn):
    from openpyxl.comments import Comment
    c = Comment(matn, "PHASE 2A.3")
    c.width, c.height = 380, 130
    return c


def _royxat(ws, ustun_harfi, qiymatlar, satr_soni):
    """Ochiladigan ro'yxat — ekspert erkin matn yozib ketmasin."""
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type="list",
                        formula1='"' + ",".join(qiymatlar) + '"',
                        allow_blank=True, showDropDown=False)
    dv.error = "Faqat ro'yxatdagi qiymat"
    ws.add_data_validation(dv)
    dv.add(f"{ustun_harfi}2:{ustun_harfi}{satr_soni + 1}")


def _sariq(ws, ustunlar, satr_soni):
    from openpyxl.styles import PatternFill
    f = PatternFill("solid", fgColor=TOLDIR_FON)
    for r in range(2, satr_soni + 2):
        for c in ustunlar:
            ws.cell(r, c).fill = f


# ----------------------------------------------------------------
def _malumot():
    from tools.biologiya.hisobot_v2 import qatorlar, _reflar
    return qatorlar(), _reflar()


def varaq_korsatma(wb):
    """Ekspertga topshiriq matni — daftarning BIRINCHI varag'i.

    Ko'rsatma daftar bilan birga yuradi: alohida xat yo'qolib
    ketishi mumkin, varaq esa fayldan ajralmaydi.
    """
    ws = wb.create_sheet("Ko'rsatma", 0)
    _jadval(ws, ["#", "Ko'rsatma"], [5, 120])
    ws.append([None, "UZZEHN BIOLOGIYA — INSON EKSPERT KO'RIGI"])
    ws.append([None, ""])
    ws.append([None, "Vazifa: 30 ta biologiya savolini MUSTAQIL ko'rib "
                     "chiqish."])
    ws.append([None, "Agent taklifi — faqat yordamchi taklif. Kanonik "
                     "qaror EMAS."])
    ws.append([None, ""])
    ws.append([None, "TO'LDIRILADIGAN USTUNLAR (Review_30 varag'i, "
                     "sariq kataklar):"])
    for m in ("expert_status", "expert_section", "expert_topic",
              "expert_subtopic", "expert_skill",
              "diagnostic_skill_target", "question_ambiguity_reviewed",
              "expert_note", "expert_name", "reviewed_at"):
        ws.append([None, f"    {m}"])
    ws.append([None, ""])
    ws.append([None, "QOIDALAR"])
    for i, matn in enumerate([
        "APPROVED — agent mappingi to'liq to'g'ri bo'lsa.",
        "CHANGED — to'g'ri mappingni o'zingiz kiriting.",
        "UNCERTAIN — aniq qaror bera olmasangiz.",
        "TAXONOMY_GAP — savolga mos kanonik tugun mavjud bo'lmasa.",
        "SOURCE_REVIEW_REQUIRED — savol yoki manba matni yetarlicha "
        "aniq bo'lmasa.",
        "Savol diagnostikaga yaroqli bo'lsa: diagnostic_skill_target "
        "ni 17 kanonik kompetensiyadan tanlang.",
        "Savol ikki ma'noli yoki bahsli bo'lsa: "
        "question_ambiguity_reviewed = AMBIGUOUS yoki UNCERTAIN.",
        "Q29 ga alohida e'tibor: agent 1.00 similarity bilan "
        "NOTO'G'RI mapping qilgan tarixiy regression savoli.",
        "Agent taklifini AVTOMATIK tasdiqlamang. Savol va manbani "
        "o'zingiz tekshiring.",
        "Ko'rik tugagach faylni qaytaring. Eligibility va agreementni "
        "tizim qayta hisoblaydi.",
    ], start=1):
        ws.append([i, matn])
    ws.append([None, ""])
    ws.append([None, "ESLATMA: bu ustunlarni agent to'ldirmaydi. "
                     "expert_name — sizning ismingiz; audit log har "
                     "o'zgarishni HUMAN_EXPERT nomi bilan yozadi."])
    ws.append([None, "Boshqa varaqlar: OCR_Verify_6sinf (7 savol), "
                     "Image_Review (3), TCR (1), SCR, "
                     "Disagreement_Review, Yoriqnoma."])
    from openpyxl.styles import Font
    ws.cell(2, 2).font = Font(bold=True, size=13)
    for r in (7, 18):
        ws.cell(r, 2).font = Font(bold=True)
    return ws.max_row - 1


def varaq_review(wb, rows, refs):
    ws = wb.active
    ws.title = "Review_30"
    _jadval(ws, [
        "question_id", "question_text", "correct_answer",
        "source_book", "source_page", "source_paragraphs",
        "source_status", "image_dependent",
        "agent_suggested_section", "agent_suggested_topic",
        "agent_suggested_subtopic", "agent_suggested_skill",
        "agent_confidence", "agent_note",
        "machine_suggested_subtopic", "machine_similarity_score",
        "EKSPERT >>", "expert_section", "expert_topic", "expert_subtopic",
        "expert_skill", "expert_status", "expert_confidence",
        "expert_name", "reviewed_at", "expert_note",
        "diagnostic_skill_target", "question_ambiguity_reviewed",
    ], [13, 96, 8, 22, 22, 40, 24, 12,
        26, 30, 40, 16, 13, 66,
        34, 22,
        4, 26, 30, 40, 16, 22, 15, 16, 12, 50, 24, 28],
        izohlar={
            16: "MASHINA BALLI — so'z ustma-ustligi.\n"
                "BU CONFIDENCE EMAS, CORRECTNESS EMAS.\n"
                "1.00 ball olgan 5 taklifdan 4 tasi XATO chiqqan "
                "(Q29 «Xlamidomonada» -> ekologiya).\n"
                "Ball bo'yicha saralab, ommaviy tasdiqlash TAQIQLANADI.",
            22: "APPROVED — agent taklifi to'g'ri\n"
                "CHANGED — boshqa tugun tanladingiz\n"
                "UNCERTAIN — hal qila olmadingiz\n"
                "TAXONOMY_GAP — mos tugun taksonomiyada yo'q\n"
                "SOURCE_REVIEW_REQUIRED — avval manba tekshirilsin\n\n"
                "taxonomy_verified = true FAQAT APPROVED yoki CHANGED da.",
            23: "Sizning ishonchingiz. Mashina balliga bog'liq emas.",
            27: "Savol AYNAN qaysi mahoratni o'lchaydi.\n"
                "Diagnostika uchun shart: nimani o'lchayotgani "
                "noaniq savol diagnostikaga yaramaydi.\n\n"
                "Bo'sh qolsa: diagnostic_pilot_eligible = false.",
            28: "OK — savol bir ma'noli\n"
                "AMBIGUOUS — bir nechta javob asosli bo'lishi mumkin\n"
                "UNCERTAIN — hal qila olmadingiz\n\n"
                "Faqat OK diagnostika pilotiga yo'l ochadi. Bu bank "
                "shartidan ALOHIDA: savol bankka kirsa ham "
                "diagnostikaga yaramasligi mumkin.",
        })

    for r in rows:
        shu = refs[r["question_id"]]
        asosiy = [x for x in shu if x["relation_type"] == "PRIMARY"]
        par = sorted({f"{x['source_book_id']} {x['page']}-bet "
                      f"{x['paragraph'] or '?'} [{x['relation_type']}]"
                      for x in shu})
        ws.append([
            r["question_id"], r["question_preview"], r["correct_answer"],
            ", ".join(r["books"]),
            ", ".join(str(x["page"]) for x in asosiy),
            "; ".join(par), r["source_status"], r["image_dependent"],
            r["agent_section_nom"], r["agent_topic_nom"],
            f"{r['agent_subtopic_id']} — {r['agent_subtopic_nom']}",
            r["agent_skill_id"], r["agent_confidence"], r["agent_note"],
            r["suggested_subtopic"], r["suggestion_score"],
            "", None, None, None, None, None, None, None, None, None,
            None, None,
        ])
    n = len(rows)
    _sariq(ws, range(18, 29), n)
    _royxat(ws, "V", STATUS, n)           # expert_status
    _royxat(ws, "W", ISHONCH, n)          # expert_confidence
    _royxat(ws, "U", _mahoratlar(), n)    # expert_skill
    _royxat(ws, "AA", _mahoratlar(), n)   # diagnostic_skill_target
    _royxat(ws, "AB", ["OK", "AMBIGUOUS", "UNCERTAIN"], n)


def _mahoratlar():
    from bot.models_oquv import KOMPETENSIYA_NOMI
    return list(KOMPETENSIYA_NOMI)


def varaq_ocr(wb, rows, refs):
    """6-sinf OCR_DRAFT betlarini blok-blok tekshirish."""
    ws = wb.create_sheet("OCR_Verify_6sinf")
    _jadval(ws, [
        "ustuvorlik", "question_id", "source_book", "pdf_page",
        "sahifa_rasmi", "blok_no", "ocr_text", "normal_text", "engine_ishonch",
        "engine_sifat", "normalizatsiya", "biologik_xavf",
        "EKSPERT >>", "verified_text", "ocr_verdict",
        "termin_ok", "son_foiz_ok", "lotincha_nom_ok", "apostrof_ok",
        "rasm_caption_ok", "jadval_ok", "paragraf_chegarasi_ok",
        "ocr_reviewed_by", "ocr_reviewed_at", "ocr_note",
    ], [11, 13, 11, 9, 44, 8, 60, 60, 12, 12, 34, 44,
        4, 60, 14, 11, 13, 16, 12, 15, 10, 20, 15, 12, 44],
        izohlar={
            1: "1 — PRIMARY bet (avval shular tekshirilsin, 6 bet)\n"
               "2 — SUPPORTING / BOUNDARY bet",
            9: "OCR dvigatelining ishonchi.\n"
               "BU KANONIK QAROR EMAS — 0.99 ball ham noto'g'ri "
               "termin chiqargan bo'lishi mumkin.\n"
               "Qaror sahifa rasmiga qarab qabul qilinadi.",
            14: "Betdagi HAQIQIY matn. Faqat sahifa rasmi bilan "
                "solishtirgandan keyin to'ldiriladi.\n"
                "Bo'sh qolsa: ocr_status = OCR_DRAFT bo'lib qoladi.",
        })

    ocr_papka = FAN / "06_ocr"
    kerak = [r for r in rows if r["source_status"] == "SOURCE_OCR_DRAFT"]
    satr = 0
    # PRIMARY betlar birinchi bo'lsin: ekspert 23 betning hammasini
    # birdan emas, avval 6 ta hal qiluvchi betni ko'radi.
    ish = []
    for r in kerak:
        for x in refs[r["question_id"]]:
            if x["ocr_based"] and x.get("pdf_page"):
                ish.append((1 if x["relation_type"] == "PRIMARY" else 2,
                            r, x["source_book_id"], x["pdf_page"]))
    korilgan = set()
    for ustuvor, r, kod, bet in sorted(
            ish, key=lambda z: (z[0], z[1]["question_id"], z[3])):
        if (r["question_id"], kod, bet) in korilgan:
            continue
        korilgan.add((r["question_id"], kod, bet))
        if True:
            yol = ocr_papka / kod / f"p{bet:03d}.json"
            if not yol.exists():
                continue
            y = json.loads(yol.read_text(encoding="utf-8"))
            for b in y["bloklar"]:
                ws.append([
                    ustuvor, r["question_id"], kod, bet,
                    y["rasm_fayl"], b["no"],
                    b["ocr_text"], b["normal_text"], b["ishonch"],
                    b["sifat"], "; ".join(b["ozgarish"])[:200],
                    "; ".join(b["xavf"])[:200],
                    "", None, None, None, None, None, None, None, None,
                    None, None, None, None,
                ])
                satr += 1
    _sariq(ws, range(14, 26), satr)
    _royxat(ws, "O", ["VERIFIED", "CORRECTED", "UNREADABLE"], satr)
    for harf in "PQRSTUV":
        _royxat(ws, harf, ["HA", "YO'Q", "TEGISHLI EMAS"], satr)
    return satr


def varaq_rasm(wb, rows, refs):
    ws = wb.create_sheet("Image_Review")
    _jadval(ws, [
        "question_id", "question_text", "savoldagi_rasm_tavsifi",
        "darslikdagi_nomzod_rasm", "sahifa_rasmi",
        "EKSPERT >>", "image_review_result", "image_provenance",
        "izoh", "reviewed_by", "reviewed_at",
    ], [13, 90, 40, 40, 44, 4, 22, 30, 60, 16, 12],
        izohlar={
            7: "MATCH — savoldagi rasm darslik rasmi bilan bir xil\n"
               "NOT_MATCH — boshqa rasm (provenansi alohida qoladi)\n"
               "UNCERTAIN — aniqlab bo'lmadi\n\n"
               "MATCH bo'lmasa savol bankka KIRMAYDI.",
        })
    rasmli = [r for r in rows if r["image_dependent"]]
    nomzod = {
        "NMT02-Q01": ("DNK qo'sh zanjiri, 1 va 2 raqamlangan",
                      "10-sinf darsligidagi DNK tuzilishi sxemasi"),
        "NMT02-Q25": ("Odam skeletining bir qismi, 1-2-3 raqamlangan",
                      "drs08a 27-bet, 14-rasm «Odam tanasi skeleti»"),
        "NMT02-Q26": ("Eyler-Venn diagrammasi: Prokariot / Eukariot",
                      "diagramma — darslikda to'g'ridan-to'g'ri yo'q"),
    }
    for r in rasmli:
        a, b = nomzod.get(r["question_id"], ("", ""))
        bet = [x for x in refs[r["question_id"]]
               if x["relation_type"] in ("PRIMARY", "SUPPORTING")]
        rasm_yol = ""
        for x in bet:
            p = FAN / "06_ocr" / x["source_book_id"] / \
                f"p{(x.get('pdf_page') or 0):03d}.png"
            if p.exists():
                rasm_yol = str(p.relative_to(ILDIZ))
                break
        ws.append([r["question_id"], r["question_preview"], a, b,
                   rasm_yol, "", None, None, None, None, None])
    n = len(rasmli)
    _sariq(ws, range(7, 12), n)
    _royxat(ws, "G", RASM_QAROR, n)
    return n


def varaq_tcr(wb):
    ws = wb.create_sheet("TCR")
    _jadval(ws, ["TCR_ID", "holat", "reason", "tegishli savollar",
                 "current_node", "proposed_action",
                 "EKSPERT >>", "expert_decision",
                 "yangi_node_nomi", "yangi_node_otasi",
                 "remap_target_node", "asos",
                 "expert_name", "reviewed_at", "note"],
            [9, 10, 76, 20, 34, 60, 4, 24, 40, 18, 22, 60, 20, 12, 44],
            izohlar={
                8: "ACCEPT_EXISTING — mavjud tugun yetarli, yangi node "
                   "kerak emas\n"
                   "CREATE_V2_NODE — yangi qismiy mavzu kerak\n"
                   "REMAP — savollar boshqa MAVJUD tugunga ko'chiriladi\n"
                   "REJECT — so'rov asossiz, bo'shliq yo'q\n\n"
                   "CREATE_V2_NODE tanlansa: o'zgarish FAQAT "
                   "BIO_MS_TAXONOMY_V2 orqali kiritiladi. "
                   "BIO_MS_TAXONOMY_V1 overwrite QILINMAYDI.",
                9: "Faqat CREATE_V2_NODE uchun.",
                10: "Faqat CREATE_V2_NODE uchun — ota tugun ID si.",
                11: "Faqat REMAP uchun — mavjud tugun ID si.",
            })
    tcr = json.loads((FAN / "05_taksonomiya" / "_ekspert_qarorlar.json")
                     .read_text(encoding="utf-8"))["ozgartirish_talablari"]
    for c in tcr:
        ws.append([c["id"], c["holat"], c["sabab"], "Q29, Q30",
                   "B04.M02.Q02 — O'simliklarning asosiy bo'limlari",
                   "Taklif: B04.M02 ostida «Suvo'tlar bo'limlari "
                   "(yashil, qizil, jigarrang)» qismiy mavzusi",
                   "", None, None, None, None, None, None, None, None])
    _sariq(ws, range(8, 16), len(tcr))
    _royxat(ws, "H", ["ACCEPT_EXISTING", "CREATE_V2_NODE", "REMAP",
                      "REJECT"], len(tcr))
    return len(tcr)


def varaq_scr(wb):
    """SKILL_CHANGE_REQUEST — mahorat modeli yetmasa (§12).\n"
    Ekspert yangi mahoratni O'ZI to'qimaydi: bo'sh so'rov qatorlari
    beriladi, qaror alohida qabul qilinadi. Kanonik model
    `bot/models_oquv.py` da, unga qo'l tegmaydi.
    """
    ws = wb.create_sheet("SCR")
    _jadval(ws, ["SCR_ID", "question_id", "reason",
                 "eng yaqin mavjud skill", "taklif qilingan skill nomi",
                 "ta'rif", "EKSPERT >>", "expert_decision",
                 "reviewed_by", "reviewed_at", "note"],
            [9, 13, 70, 26, 34, 60, 4, 22, 20, 12, 50],
            izohlar={
                8: "ACCEPTED — model kengaytiriladi (alohida qaror)\n"
                   "REJECTED — mavjud skill yetarli\n"
                   "DEFERRED — keyinroq\n\n"
                   "ACCEPTED bo'lsa ham skill shu yerda "
                   "QO'SHILMAYDI: kanonik model alohida "
                   "o'zgartiriladi.",
            })
    for i in range(1, 6):
        ws.append([f"SCR-{i:02d}", None, None, None, None, None,
                   "", None, None, None, None])
    _sariq(ws, range(2, 12), 5)
    _royxat(ws, "H", ["ACCEPTED", "REJECTED", "DEFERRED"], 5)
    _royxat(ws, "D", _mahoratlar(), 5)
    return 5


def varaq_disagreement(wb):
    """DISAGREEMENT_REVIEW (§16).\n"
    Ikki ekspert kelishmasa, darhol «biri xato» deb yozilmaydi.
    Sabab ko'pincha savolda emas: taksonomiya, manba yoki
    qo'llanma noaniq bo'ladi.
    """
    ws = wb.create_sheet("Disagreement_Review")
    _jadval(ws, ["question_id", "expert1_subtopic", "expert2_subtopic",
                 "expert1_skill", "expert2_skill", "farq_turi",
                 "HAKAM >>", "sabab_tasnifi", "yakuniy_subtopic",
                 "yakuniy_skill", "qoshimcha_amal", "reviewed_by",
                 "reviewed_at", "note"],
            [13, 34, 34, 16, 16, 20, 4, 30, 34, 16, 30, 20, 12, 50],
            izohlar={
                8: "TAXONOMY_UNCLEAR — taksonomiya noaniq\n"
                   "SOURCE_UNCLEAR — manba noaniq\n"
                   "SKILL_DEFINITION_UNCLEAR — mahorat ta'rifi noaniq\n"
                   "QUESTION_MULTIDOMAIN — savol ko'p sohali\n"
                   "GUIDELINE_INSUFFICIENT — qo'llanma yetarli emas\n"
                   "EXPERT_ERROR — haqiqatan xato\n\n"
                   "EXPERT_ERROR eng OXIRGI variant.",
            })
    ws.append(["(ikki ekspert natijasi kelgach avtomatik to'ladi)",
               None, None, None, None, None, "", None, None, None,
               None, None, None, None])
    _sariq(ws, range(8, 15), 1)
    _royxat(ws, "H", ["TAXONOMY_UNCLEAR", "SOURCE_UNCLEAR",
                      "SKILL_DEFINITION_UNCLEAR", "QUESTION_MULTIDOMAIN",
                      "GUIDELINE_INSUFFICIENT", "EXPERT_ERROR"], 1)
    _royxat(ws, "K", ["TCR", "SCR", "GUIDELINE_UPDATE", "NONE"], 1)
    return 1


def varaq_ikkinchi(wb, rows):
    ws = wb.create_sheet("Ikkinchi_ekspert")
    _jadval(ws, ["question_id", "question_text", "agent_suggested_subtopic",
                 "tanlash sababi", "EKSPERT-2 >>", "expert2_subtopic",
                 "expert2_skill", "expert2_status", "reviewed_by", "sana"],
            [13, 90, 40, 44, 4, 40, 16, 22, 16, 12],
            izohlar={
                6: "Bu varaqni BIRINCHI ekspert TO'LDIRMAYDI.\n"
                   "Maqsad — mapping izchilligini o'lchash: ikki "
                   "ekspert bir xil tugunni tanlaydimi.\n"
                   "Kelishmovchilik yuqori chiqsa, muammo taksonomiyada "
                   "yoki mapping qo'llanmasida, ekspertda emas.",
            })
    sabab = {
        "NMT02-Q03": "agent ishonchi LOW — ko'p mavzuli atama jadvali",
        "NMT02-Q29": "agent ishonchi LOW — taksonomiya bo'shlig'i (TCR-01)",
        "NMT02-Q30": "agent ishonchi LOW — taksonomiya bo'shlig'i (TCR-01)",
        "NMT02-Q07": "mashina 1.00 ball bilan boshqa tugunni bergan",
        "NMT02-Q14": "manba sinfi (9) va tanlangan bo'lim (B05) farq qiladi",
        "NMT02-Q21": "savol ikki tipga tegishli (yassi chuvalchang + mollyuska)",
        "NMT02-Q01": "rasmga bog'liq",
        "NMT02-Q25": "rasmga bog'liq + 8-sinf revalidatsiyasi",
        "NMT02-Q15": "uch xil taksonomik daraja aralashgan",
        "NMT02-Q16": "oila darajasidagi nozik farq",
    }
    xarita = {r["question_id"]: r for r in rows}
    for qid in IKKINCHI_EKSPERT:
        r = xarita[qid]
        ws.append([qid, r["question_preview"],
                   f"{r['agent_subtopic_id']} — {r['agent_subtopic_nom']}",
                   sabab[qid], "", None, None, None, None, None])
    n = len(IKKINCHI_EKSPERT)
    _sariq(ws, range(6, 11), n)
    _royxat(ws, "H", STATUS, n)
    return n


def varaq_yoriqnoma(wb, sonlar):
    ws = wb.create_sheet("Yoriqnoma")
    _jadval(ws, ["bo'lim", "qoida"], [30, 116])
    for a, b in [
        ("Kim to'ldiradi",
         "Inson biologiya eksperti. Sariq kataklar — siznики; qolgani "
         "faqat ma'lumot uchun."),
        ("Mashina balli",
         "machine_similarity_score — so'z ustma-ustligi. CONFIDENCE ham,\n"
         "CORRECTNESS ham emas. 30 savoldan mashina faqat 4 tasida "
         "to'g'ri chiqqan; 1.00 ballli 5 taklifdan 4 tasi xato. Ball "
         "bo'yicha saralab ommaviy tasdiqlash TAQIQLANADI."),
        ("Agent taklifi",
         "agent_* ustunlari — bu ham taklif, qaror emas. Ular\n"
         "AGENT_PROPOSED holatida."),
        ("expert_status",
         "APPROVED / CHANGED / UNCERTAIN / TAXONOMY_GAP /\n"
         "SOURCE_REVIEW_REQUIRED. taxonomy_verified = true faqat\n"
         "APPROVED yoki CHANGED da."),
        ("Bankka kirish sharti",
         "answer_key_verified AND source_verified_canonical AND "
         "taxonomy_verified AND expert_reviewed. To'rttasi ham true "
         "bo'lmaguncha bank_eligible = false."),
        ("Taksonomiya",
         "BIO_MS_TAXONOMY_V1 muzlatilgan: 9 bo'lim / 30 mavzu / 196\n"
         "qismiy mavzu. Yangi tugun bu yerda qo'shilmaydi — TCR varag'i "
         "orqali TAXONOMY_REVISION_V2 ga chiqadi."),
        ("Manba",
         "8-sinf: 2019-nashr kanonik, 2014 REFERENCE_ONLY. 2014 ning §\n"
         "raqami, beti va mavzu tartibi 2019 ga KO'CHIRILMAYDI."),
        ("BOUNDARY_PAGE",
         "Bir betda ikki § kesishsa, bu holat saqlanadi. Bitta § ni "
         "majburan yagona manba deb yozmang; PRIMARY / SUPPORTING /\n"
         "BOUNDARY_PAGE munosabatlari qoladi."),
        ("verified_text",
         "Faqat sahifa rasmi bilan solishtirgandan keyin to'ldiriladi.\n"
         "OCR dvigatelining ishonchi kanonik qaror emas."),
        ("Rasm",
         "image_review_result = MATCH bo'lmaguncha rasmga bog'liq savol "
         "bankka kirmaydi."),
        ("Diagnostika — ikki darvoza",
         "diagnostic_pilot_eligible — savolni SANDBOX / PILOT / "
         "kalibratsiya namunasida ishlatishga ruxsat beradi. Uning "
         "uchun sizdan ikkita ustun kerak: diagnostic_skill_target va "
         "question_ambiguity_reviewed. diagnostic_eligible esa "
         "production uchun va u pilot javoblaridan chiqadigan empirik "
         "ko'rsatkichni talab qiladi — hozircha ochilmaydi."),
        ("Pilot izolyatsiyasi",
         "Pilot rejimida berilgan savol o'quvchining o'zlashtirishiga, "
         "reytingiga, sertifikat natijasiga va adaptiv yo'liga ta'sir "
         "qilmaydi."),
    ]:
        ws.append([a, b])
    ws.append([])
    ws.append(["QATOR SONLARI", ""])
    for k, v in sonlar.items():
        ws.append([k, v])


def main() -> int:
    from openpyxl import Workbook
    rows, refs = _malumot()
    wb = Workbook()
    varaq_review(wb, rows, refs)
    n_kors = varaq_korsatma(wb)
    n_ocr = varaq_ocr(wb, rows, refs)
    n_rasm = varaq_rasm(wb, rows, refs)
    n_tcr = varaq_tcr(wb)
    n_scr = varaq_scr(wb)
    n_dis = varaq_disagreement(wb)
    varaq_yoriqnoma(wb, {
        "Ko'rsatma": n_kors, "Review_30": len(rows), "OCR_Verify_6sinf": n_ocr,
        "Image_Review": n_rasm, "TCR": n_tcr, "SCR": n_scr,
        "Disagreement_Review": n_dis,
    })
    from tools.biologiya.hisobot_v2 import versiya_varaq
    versiya_varaq(wb, "BIO_HUMAN_REVIEW_V1", "AWAITING_HUMAN_REVIEW",
                  "Bo'sh ish daftari. Inson ekspert to'ldiradi.")
    wb.save(CHIQISH)
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}")
    for ws in wb:
        print(f"   {ws.title:20s} {ws.max_row - 1:5d} qator")

    # Ikkinchi ekspert ALOHIDA faylda: birinchi ekspert qarorini
    # ko'rmasligi kerak (§15). Bitta faylda tursa, qo'shni varaqni
    # ochib qo'yish juda oson.
    wb2 = Workbook()
    wb2.remove(wb2.active)
    n_ikki = varaq_ikkinchi(wb2, rows)
    ikki_yol = FAN / "Biology_Second_Expert.xlsx"
    wb2.save(ikki_yol)
    print(f"Yozildi: {ikki_yol.relative_to(ILDIZ)}  ({n_ikki} qator)")
    print("   — mustaqil ko'rik uchun: birinchi ekspert qarori yo'q")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
