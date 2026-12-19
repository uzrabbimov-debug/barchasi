# -*- coding: utf-8 -*-
"""nmt02 ning 30 savoli uchun taksonomiya mapping qarorlari.

MUHIM — KIM QAROR QILDI
Bu jadvaldagi qarorlarni INSON EKSPERT emas, agent tuzgan. Shuning
uchun har qator:

    review_status = AGENT_PROPOSED     (EXPERT_CONFIRMED emas)
    expert_name   = None               (inson ismi yozilmaydi)
    taxonomy_verified = false

Inson ekspert tasdiqlamaguncha bu mapping kanonik emas va
`bank_eligible` yoqilmaydi. Bu — foydalanuvchi qo'ygan
«Expert tasdig'isiz: canonical mappingga aylanmasin» qoidasi.

QAROR QOIDALARI
1. B08 va B09 — spec01 dagi TOPSHIRIQ TURI bo'limlari (masala,
   mantiqiy test), mazmun bo'limlari emas. Shuning uchun masala
   savolining mazmun tuguni B01-B07 dan olinadi, B09 esa
   `topshiriq_turi_id` sifatida ALOHIDA yoziladi. Aks holda bir
   savol ikki xil darajadagi tugunga tortilib qolardi.
2. Bir savol bir nechta tugunga tayansa, biri PRIMARY, qolgani
   SUPPORTING bo'ladi — majburan bitta tugunga siqilmaydi.
3. Taksonomiyada mos tugun yo'q bo'lsa: eng yaqin tugun + LOW
   ishonch + TAXONOMY_CHANGE_REQUEST. Tugun O'ZI QO'SHILMAYDI.
4. Qiyinlik — pedagogik baho. `ITEM_CALIBRATION_AVAILABLE = false`,
   shuning uchun bu HECH QACHON empirik Rasch qiyinligi emas.

    venv/Scripts/python.exe tools/biologiya/ekspert_qaror.py
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
TAKSONOMIYA = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
CHIQISH = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"

KUN = date.today().isoformat()

# (qismiy_id, mahorat, qiyinlik, ishonch, qo'shimcha tugunlar,
#  topshiriq_turi, izoh)
#
# qo'shimcha tugunlar -> SUPPORTING munosabat
QAROR: dict[str, dict] = {
    "NMT02-Q01": dict(
        tugun="B02.M02.Q04", mahorat="rasm_tahlil", qiyinlik="EASY",
        ishonch="HIGH", rasmga_bogliq=True,
        izoh="DNK nukleotidining qismlari rasmda raqamlangan; mazmun "
             "«nuklein kislotalar tuzilishi» qismiy mavzusiga tegishli."),
    "NMT02-Q02": dict(
        tugun="B02.M01.Q06", mahorat="tuzilish_funksiya", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Plastida — organoid; savol organoid tuzilishi bilan "
             "vazifasini bog'lashni so'raydi."),
    "NMT02-Q03": dict(
        tugun="B02.M04.Q08", mahorat="termin", qiyinlik="MEDIUM",
        ishonch="LOW",
        qollab=["B02.M04.Q02", "B02.M05.Q05"],
        izoh="Jadvaldagi 5 atama uch xil qismiy mavzuga tarqalgan "
             "(gomeostaz, ontogenez, ovogenez, shizogoniya, interkinez). "
             "Bitta PRIMARY tugun shartli — inson ekspert hal qilsin."),
    "NMT02-Q04": dict(
        tugun="B02.M02.Q04", mahorat="taqqoslash", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Maltoza va saxaroza — uglevodlar; organik birikmalar "
             "tuzilishi va xilma-xilligi qismiy mavzusi."),
    "NMT02-Q05": dict(
        tugun="B02.M05.Q01", mahorat="tuzilish", qiyinlik="EASY",
        ishonch="HIGH",
        izoh="Birlamchi belbog' — xromosoma tuzilishi elementi."),
    "NMT02-Q06": dict(
        tugun="B02.M02.Q04", mahorat="hisoblash", qiyinlik="MEDIUM",
        ishonch="MEDIUM", topshiriq_turi="B09.M01",
        izoh="Chargaff qoidasi bo'yicha vodorod bog' hisobi. Mazmun "
             "tuguni — nuklein kislotalar; B09.M01 topshiriq turi."),
    "NMT02-Q07": dict(
        tugun="B04.M01.Q03", mahorat="tuzilish_funksiya", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Qirqquloq gametofiti — sporali o'simliklar qismiy mavzusi."),
    "NMT02-Q08": dict(
        tugun="B02.M05.Q06", mahorat="taqqoslash", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Profaza (a) va anafaza (b) belgilarini ajratish — mitoz "
             "va meyoz bosqichlari."),
    "NMT02-Q09": dict(
        tugun="B02.M06.Q08", mahorat="termin", qiyinlik="EASY",
        ishonch="HIGH",
        izoh="Epistaz — noallel genlarning o'zaro ta'siri."),
    "NMT02-Q10": dict(
        tugun="B02.M07.Q02", mahorat="klassifikatsiya", qiyinlik="MEDIUM",
        ishonch="HIGH", qollab=["B02.M07.Q04"],
        izoh="Fenotipik (modifikatsion) o'zgaruvchanlikni irsiy "
             "o'zgaruvchanlikdan ajratish talab qilinadi."),
    "NMT02-Q11": dict(
        tugun="B02.M06.Q04", mahorat="genetik_masala", qiyinlik="HARD",
        ishonch="HIGH", topshiriq_turi="B09.M03",
        izoh="Diduragay tahliliy chatishtirish; mazmun — Mendel "
             "qonunlari, topshiriq turi — B09.M03."),
    "NMT02-Q12": dict(
        tugun="B02.M06.Q07", mahorat="genetik_masala", qiyinlik="HARD",
        ishonch="HIGH", topshiriq_turi="B09.M04",
        qollab=["B02.M06.Q08", "B05.M01.Q05"],
        izoh="X xromosomaga birikkan raxit + qon guruhlari (ko'p allel). "
             "Qon guruhlari qismiy mavzusi qo'llab-quvvatlovchi."),
    "NMT02-Q13": dict(
        tugun="B02.M05.Q04", mahorat="klassifikatsiya", qiyinlik="HARD",
        ishonch="MEDIUM", topshiriq_turi="B09.M05",
        qollab=["B02.M05.Q07", "B02.M04.Q02"],
        izoh="Mitoz natijasida hosil bo'ladigan hujayralarni ajratish; "
             "o'simlik va hayvon gametogenezini ham talab qiladi."),
    "NMT02-Q14": dict(
        tugun="B05.M02.Q06", mahorat="klassifikatsiya", qiyinlik="EASY",
        ishonch="MEDIUM", qollab=["B01.M01.Q03", "B01.M01.Q04"],
        izoh="Kasallik qo'zg'atuvchisini virus/bakteriyaga ajratish. "
             "Havola 9-sinf sitologiya darsligiga — mazmun «viruslar "
             "olami» tuguniga ham tegishli bo'lishi mumkin; ikkilanish "
             "yashirilmadi."),
    "NMT02-Q15": dict(
        tugun="B03.M01.Q02", mahorat="klassifikatsiya", qiyinlik="HARD",
        ishonch="HIGH", qollab=["B04.M02.Q02"],
        izoh="Bo'lim / sinf / oila taksonomik birliklarini farqlash."),
    "NMT02-Q16": dict(
        tugun="B04.M02.Q04", mahorat="ketma_ketlik", qiyinlik="HARD",
        ishonch="HIGH",
        izoh="To'rt oilaning gul formulasidan changchi sonini chiqarib, "
             "tartiblash."),
    "NMT02-Q17": dict(
        tugun="B04.M02.Q03", mahorat="taqqoslash", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Boychechak va qo'ng'irbosh — ikkalasi ham bir "
             "urug'pallalilar; sinf tavsifi qismiy mavzusi."),
    "NMT02-Q18": dict(
        tugun="B04.M01.Q03", mahorat="taqqoslash", qiyinlik="HARD",
        ishonch="HIGH",
        izoh="Sharq sauri (ochiq urug'li) va zuhrasoch (sporali) — "
             "bitta qismiy mavzu ikkalasini qamraydi."),
    "NMT02-Q19": dict(
        tugun="B04.M04.Q02", mahorat="klassifikatsiya", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Suvda-quruqlikda yashovchilarni sudralib yuruvchi va "
             "baliqlardan ajratish — sinflar tavsifi."),
    "NMT02-Q20": dict(
        tugun="B04.M03.Q10", mahorat="taqqoslash", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Langust (qisqichbaqasimon) va kolorado qo'ng'izi "
             "(hasharot) — ikkalasi bo'g'imoyoqlilar tipi ichida."),
    "NMT02-Q21": dict(
        tugun="B04.M03.Q07", mahorat="klassifikatsiya", qiyinlik="HARD",
        ishonch="MEDIUM", qollab=["B04.M03.Q09"],
        izoh="Exinokokk va oq planariya — yassi chuvalchanglar; "
             "chuchuk suv shillig'i — molluskalar. Ikki tip."),
    "NMT02-Q22": dict(
        tugun="B04.M04.Q02", mahorat="taqqoslash", qiyinlik="HARD",
        ishonch="HIGH", qollab=["B04.M04.Q03"],
        izoh="Zagorsk (tovuq zoti) va Xolmogor (qoramol zoti) — "
             "qushlar va sutemizuvchilar sinflarini taqqoslash."),
    "NMT02-Q23": dict(
        tugun="B05.M02.Q03", mahorat="termin", qiyinlik="EASY",
        ishonch="HIGH",
        izoh="Gastrit — ovqat hazm qilish organlari kasalligi."),
    "NMT02-Q24": dict(
        tugun="B05.M02.Q03", mahorat="jarayon", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Nafas olish mexanikasi: qovurg'alararo va diafragma "
             "muskullari. Savoldagi 3500 ml — kontekst, hisob emas."),
    "NMT02-Q25": dict(
        tugun="B05.M01.Q03", mahorat="rasm_tahlil", qiyinlik="MEDIUM",
        ishonch="HIGH", rasmga_bogliq=True,
        izoh="Skelet rasmidagi 2-raqamli suyakni aniqlash. Rasm "
             "ko'rilmaguncha javob tekshirib bo'lmaydi."),
    "NMT02-Q26": dict(
        tugun="B01.M01.Q04", mahorat="rasm_tahlil", qiyinlik="HARD",
        ishonch="MEDIUM", rasmga_bogliq=True,
        qollab=["B02.M01.Q07"],
        izoh="Eyler-Venn diagrammasi: prokariot / eukariot. Diagramma "
             "sxema sifatida beriladi, shuning uchun rasm_tahlil."),
    "NMT02-Q27": dict(
        tugun="B06.M02.Q05", mahorat="klassifikatsiya", qiyinlik="MEDIUM",
        ishonch="HIGH",
        izoh="Himoya rangi va maskirovka — moslanuvchanlik shakllari."),
    "NMT02-Q28": dict(
        tugun="B07.M01.Q09", mahorat="klassifikatsiya", qiyinlik="MEDIUM",
        ishonch="MEDIUM", qollab=["B06.M02.Q05"],
        izoh="Namlik omiliga moslanish. Havolada 10- va 11-sinf "
             "darsliklari — ikkala tugun ham asosli."),
    "NMT02-Q29": dict(
        tugun="B04.M02.Q02", mahorat="tuzilish_funksiya", qiyinlik="MEDIUM",
        ishonch="LOW", ozgartirish_talabi="TCR-01",
        izoh="Xlamidomonada — bir hujayrali EUKARIOT yashil suvo't. "
             "Taksonomiyada aynan «suvo'tlar» tuguni yo'q. B01.M01.Q04 "
             "(«prokariot: bakteriyalar va ko'k-yashil suvo'tlari») "
             "nomiga o'xshagani uchun mashina taklifi shuni ko'rsatishi "
             "mumkin — bu XATO bo'lardi: xlamidomonada prokariot emas. "
             "Regression namunasi: suggestion_score to'g'rilikni "
             "bildirmaydi."),
    "NMT02-Q30": dict(
        tugun="B04.M02.Q02", mahorat="klassifikatsiya", qiyinlik="HARD",
        ishonch="LOW", ozgartirish_talabi="TCR-01",
        qollab=["B04.M01.Q01"],
        izoh="Gidrobiont o'simliklar: yashil, qizil, jigarrang "
             "suvo'tlar. Q29 bilan bir xil bo'shliq — «suvo'tlar» "
             "qismiy mavzusi taksonomiyada mustaqil tugun emas."),
}

# Taksonomiya o'zgartirish so'rovlari — tugun QO'SHILMAYDI, faqat
# yozib qo'yiladi va inson ekspert qaroriga havola qilinadi.
OZGARTIRISH_TALABI = [
    {
        "id": "TCR-01",
        "holat": "OCHIQ",
        "daraja": "qismiy",
        "ota_taklif": "B04.M02",
        "taklif_nom": "Suvo'tlar bo'limlari (yashil, qizil, jigarrang)",
        "sabab": "nmt02 ning 2 savoli (Q29, Q30) to'g'ridan-to'g'ri "
                 "suvo'tlarga tegishli, lekin spec01 mazmun tarkibida "
                 "eukariot suvo'tlar uchun alohida qismiy mavzu yo'q. "
                 "Mavjud yagona yaqin tugun B01.M01.Q04 faqat KO'K-YASHIL "
                 "(prokariot) suvo'tlarni qamraydi, ya'ni biologik "
                 "jihatdan noto'g'ri.",
        "yaratgan": "AGENT",
        "yaratilgan": KUN,
        "qaror": None,
        "izoh": "Bu so'rov BIO_MS_TAXONOMY_V1 ni O'ZGARTIRMAYDI. "
                "Freeze kuchda: 9 bo'lim / 30 mavzu / 196 qismiy. "
                "Qaror inson ekspertniki.",
    },
]


def _tugunlar() -> dict[str, dict]:
    t = json.loads(TAKSONOMIYA.read_text(encoding="utf-8"))
    return {n["id"]: n for n in t["tugunlar"]}


def _mahoratlar() -> set[str]:
    from bot.models_oquv import KOMPETENSIYA_NOMI
    return set(KOMPETENSIYA_NOMI)


def qur() -> list[dict]:
    tugun = _tugunlar()
    mahorat = _mahoratlar()
    xato: list[str] = []

    qatorlar = []
    for qid, q in sorted(QAROR.items()):
        qis = q["tugun"]
        if qis not in tugun:
            xato.append(f"{qid}: taksonomiyada yo'q tugun {qis}")
            continue
        if tugun[qis]["daraja"] != "qismiy":
            xato.append(f"{qid}: {qis} qismiy mavzu emas")
        if q["mahorat"] not in mahorat:
            xato.append(f"{qid}: kanonik modelda yo'q mahorat "
                        f"{q['mahorat']}")
        mav = tugun[qis]["ota"]
        bol = tugun[mav]["ota"]
        for k in q.get("qollab", []):
            if k not in tugun:
                xato.append(f"{qid}: qo'llab tugun yo'q {k}")
        tt = q.get("topshiriq_turi")
        if tt and tt not in tugun:
            xato.append(f"{qid}: topshiriq turi tuguni yo'q {tt}")

        past = q["ishonch"] == "LOW"
        qatorlar.append({
            "question_id": qid,
            # --- AGENT taklifi (inson qarori EMAS) ---
            "agent_section_id": bol,
            "agent_section_nom": tugun[bol]["nom"],
            "agent_topic_id": mav,
            "agent_topic_nom": tugun[mav]["nom"],
            "agent_subtopic_id": qis,
            "agent_subtopic_nom": tugun[qis]["nom"],
            "agent_skill_id": q["mahorat"],
            "agent_qollab_tugunlar": q.get("qollab", []),
            "agent_topshiriq_turi_id": tt,
            # Agentning o'z ishonchi. Bu mashina ballidan ham, inson
            # ekspert qarоridan ham ALOHIDA o'lchov.
            "agent_confidence": q["ishonch"],
            "agent_note": q["izoh"],
            "agent_reviewed_at": KUN,
            "review_status": ("SECOND_REVIEW_REQUIRED" if past
                              else "AGENT_PROPOSED"),
            # Qiyinlik PEDAGOGIK baho. ITEM_CALIBRATION_AVAILABLE = false,
            # shuning uchun bu empirik Rasch qiyinligi EMAS.
            "difficulty_pedagogical": q["qiyinlik"],
            "difficulty_source": "PEDAGOGICAL_JUDGEMENT",
            # Item darajasidagi kalibratsiya yo'q. Ilgari bu
            # maydon «EMPIRICAL_RASCH_DIFFICULTY» deb atalardi —
            # nom taqiqlangan atamani o'z ichiga olgani uchun
            # almashtirildi; ma'nosi o'zgarmadi.
            "item_calibration_available": False,
            "image_dependent": q.get("rasmga_bogliq", False),
            "taxonomy_change_request": q.get("ozgartirish_talabi"),
            # --- INSON EKSPERT to'ldiradigan maydonlar: bo'sh ---
            "expert_section_id": None,
            "expert_topic_id": None,
            "expert_subtopic_id": None,
            "expert_skill_id": None,
            "expert_status": None,
            "expert_confidence": None,
            "expert_reviewed": False,
            "expert_name": None,
            "reviewed_at": None,
            "expert_note": None,
            "taxonomy_verified": False,
        })

    if xato:
        for x in xato:
            print("XATO:", x)
        raise SystemExit(f"{len(xato)} ta nomuvofiqlik — yozilmadi")
    return qatorlar


def main() -> int:
    q = qur()
    CHIQISH.write_text(json.dumps(
        {"versiya": "BIO_EXPERT_MAPPING_V2_DRAFT",
         "taksonomiya": "BIO_MS_TAXONOMY_V1",
         "qaror_egasi": "AGENT — inson ekspert emas",
         "kanonik": False,
         "qarorlar": q,
         "ozgartirish_talablari": OZGARTIRISH_TALABI},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}  ({len(q)} savol)")
    from collections import Counter
    print("   holat:", dict(Counter(x["review_status"] for x in q)))
    print("   agent ishonchi:",
          dict(Counter(x["agent_confidence"] for x in q)))
    print("   bo'lim:", dict(Counter(x["agent_section_id"] for x in q)))
    print("   mahorat:", dict(Counter(x["agent_skill_id"] for x in q)))
    print("   inson ko'rigi:",
          sum(x["expert_reviewed"] for x in q), "/", len(q))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
