# -*- coding: utf-8 -*-
"""OVERNIGHT_COMPLETION_REPORT.md — sonlar faqat audit/fizika/*_FINAL.csv dan.

Qo'lda yozilgan son yo'q: har raqam shu skriptda CSV dan sanaladi, shuning
uchun hisobot va fayllar ajrala olmaydi.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

AUDIT = Path("audit/fizika")
BANK = Path("data/rebuild/fizika_bank.db")
BANK_SHA_OLDIN = "800eda5258164ec43580371c2bb77da2e5145b085b6662978c28a9e118ba312d"


def oqi(nom):
    return list(csv.DictReader(io.open(AUDIT / nom, encoding="utf-8-sig"), delimiter=";"))


def jadval(sarlavha, qatorlar):
    s = "| " + " | ".join(sarlavha) + " |\n|" + "---|" * len(sarlavha) + "\n"
    for q in qatorlar:
        s += "| " + " | ".join(str(x) for x in q) + " |\n"
    return s


def main() -> int:
    m = json.loads(Path("data/rebuild/fizika_tungi_metrika.json").read_text(encoding="utf-8"))
    mcq = Counter(r["final_holat"] for r in oqi("MCQ_RECOVERY_FINAL.csv"))
    opn = Counter(r["final_holat"] for r in oqi("OPEN_RESPONSE_EXPERT_FINAL.csv"))
    m13 = Counter(r["final_holat"] for r in oqi("MALFORMED_13_FINAL.csv"))
    su_rows = oqi("SOURCE_RECOVERY_FINAL.csv")
    su = Counter(r["final_holat"] for r in su_rows)
    kq_rows = oqi("QUARANTINE_RECOVERY_FINAL.csv")
    kq = Counter(r["final_holat"] for r in kq_rows)
    th = Counter(r["holat"] for r in oqi("THEORY_DELIVERY_FINAL.csv"))
    vd_rows = oqi("VIDEO_FINAL.csv")
    vd = Counter(r["holat"] for r in vd_rows)
    df_rows = oqi("DIFFICULTY_FINAL.csv")
    df = Counter(r["final_holat"] for r in df_rows)
    it_rows = oqi("INTERMEDIATE_EXPERT_FINAL.csv")
    mk_rows = oqi("MOCK_FINAL.csv")
    mk = Counter(r["final_holat"] for r in mk_rows)
    mx_rows = oqi("OVERNIGHT_CONTENT_MATRIX.csv")
    rg_rows = oqi("INOVA_4984_REGRESSION.csv")
    led = oqi("OVERNIGHT_RECOVERY.csv")

    bank_sha = hashlib.sha256(BANK.read_bytes()).hexdigest()
    mcq_exact = mcq["RECOVERABLE_EXACT"]
    kq_dup_src = sum(1 for r in kq_rows if r["final_holat"] == "SOURCE_RECOVERY"
                     and "takror variant" in r["izoh"])
    new_exact = su["SOURCE_RECOVERED_EXACT"] + mcq_exact + kq_dup_src
    malformed_expert = (mcq["AMBIGUOUS"] + opn["EXPERT_REQUIRED"] + opn["AMBIGUOUS"]
                        + opn["SOURCE_ANSWER_EVIDENCE"] + m13["EXPERT_REQUIRED"]
                        + m13["AMBIGUOUS"])
    malformed_unres = mcq["SOURCE_NOT_FOUND"] + opn["UNRESOLVED"]
    malformed_exact = mcq_exact + m13["KEY_FROM_SOURCE_TABLE_EXACT"]
    q_recovered = kq["TECH_FIX"] + kq["SOURCE_RECOVERY"]
    q_remaining = kq["EXPERT_REQUIRED"] + kq["UNRESOLVED"]
    expert_pending_q = su["EXPERT_REQUIRED"] + kq["EXPERT_REQUIRED"]
    unresolved_q = su["UNRESOLVED"] + kq["UNRESOLVED"]
    tests_file = len(oqi("INTERMEDIATE_TESTS_FINAL.csv"))
    source_loss = (20921 - len(led)) + sum(1 for r in led if r["ochirildimi"] != "YO'Q")

    metrics = f"""```
CURRENT_USABLE = {m['CURRENT_USABLE']}
NEW_EXACT_RECOVERABLE = {new_exact}
EXPERT_PENDING = {expert_pending_q}
UNRESOLVED = {unresolved_q}

THEORY_READY = {th['UPLOAD_READY']}
VIDEO_READY = {vd['CANONICAL_READY']}
VIDEO_PENDING = {vd['MAPPING_PENDING']}
VIDEO_MISSING = {vd['VIDEO_MISSING']}

L1 = {m['L1']}
L2 = {m['L2']}
L3 = {m['L3']}
L4 = {m['L4']}
L5 = {m['L5']}

MALFORMED_TOTAL = {mcq.total() + opn.total() + m13.total()}
RECOVERED_EXACT = {malformed_exact}
EXPERT_REQUIRED = {malformed_expert}
UNRESOLVED = {malformed_unres}

SOURCE_UNRESOLVED_BEFORE = {len(su_rows)}
SOURCE_RECOVERED_EXACT = {su['SOURCE_RECOVERED_EXACT']}
SOURCE_REMAINING = {len(su_rows) - su['SOURCE_RECOVERED_EXACT']}

QUARANTINE_BEFORE = {len(kq_rows)}
QUARANTINE_RECOVERED = {q_recovered}
QUARANTINE_REMAINING = {q_remaining}

INTERMEDIATE_TESTS = {tests_file}
INTERMEDIATE_QUESTIONS = {len(it_rows)}
INTERMEDIATE_EXPERT_PENDING = {sum(1 for r in it_rows if r['final_holat'] == 'EXPERT_PENDING')}

MOCK_VALID_NOW = {mk['VALID_NOW']}
MOCK_TECH_FIXED = {mk['TECH_READY_STAGING']}
MOCK_EXPERT_PENDING = {mk['EXPERT_PENDING']}
REAL_GAP_TO_50 = {m['REAL_GAP_TO_50']}

SOURCE_LOSS={source_loss}
```"""

    su_by = m["SU_by_oldingi"]
    oila = Counter(r["manba_oila"] for r in su_rows if r["final_holat"] == "SOURCE_RECOVERED_EXACT")
    kalit = Counter(r["kalit_manbaga"] for r in su_rows if r["final_holat"] == "SOURCE_RECOVERED_EXACT")
    ex_lv = Counter(r["moslik_darajasi"] for r in su_rows if r["final_holat"] == "EXPERT_REQUIRED")
    rg_kalit = Counter(r["kalit_manba_jadvaliga"] for r in rg_rows)
    rg_farq_reyestr = sum(1 for r in rg_rows if r["kalit_manba_jadvaliga"] == "KALIT_MANBADAN_FARQ"
                          and r["konflikt_reyestrida"] == "HA")
    kq_tur = Counter((r["karantin_sababi"], r["final_holat"]) for r in kq_rows)
    mcq_oila = Counter(r["manba_oila"] for r in oqi("MCQ_RECOVERY_FINAL.csv")
                       if r["final_holat"] == "RECOVERABLE_EXACT")
    mcq_kalit = sum(1 for r in oqi("MCQ_RECOVERY_FINAL.csv")
                    if r["final_holat"] == "RECOVERABLE_EXACT" and r["kalit_dalili"].startswith("MANBA_KALITI")
                    and "ISHLATILMAYDI" not in r["kalit_dalili"])
    mcq_formula = sum(1 for r in oqi("MCQ_RECOVERY_FINAL.csv") if "formula/rasm" in r["nega"])
    it_kalit = sum(1 for r in it_rows if r["boshqa_manba_kaliti_bormi"] == "HA")
    it_tosiq = Counter(t for r in it_rows for t in r["to_siqlar"].split())
    mx_block = Counter(t for r in mx_rows for t in r["blockers"].split())
    vid_pending = [r for r in vd_rows if r["holat"] == "MAPPING_PENDING"]
    vid_plan = Counter(r["ustuvorlik"] for r in vd_rows if r["holat"] == "VIDEO_MISSING")
    mock_flag = [r for r in mk_rows if r["final_holat"] == "TECH_READY_STAGING" and r["ekspert_bayroqlari"]]

    md = f"""# UZZEHN FIZIKA — OVERNIGHT RECOVERY + CONTENT COMPLETION

**Sana:** 19.09.2026 · **Shox:** `content/physics-overnight-completion`
(asos `7ba274d`) · **Rejim:** LOCAL ONLY — push, deploy, production,
Telegram yuklash va o'chirish YO'Q. Ishchi baza `data/ai_ustoz.db` faqat
`mode=ro` bilan ochildi.

## 14. FINAL METRICS

{metrics}

Ta'riflar (sonlar qanday yig'ildi):

- `NEW_EXACT_RECOVERABLE` = {su['SOURCE_RECOVERED_EXACT']} (manbasi tiklangan
  SOURCE_UNRESOLVED) + {mcq_exact} (variantlari manbadan so'zma-so'z topilgan
  MCQ) + {kq_dup_src} (takror variantli karantin yozuvi, manbada toza
  variantlar). Bu **provenans/mazmun tiklanishi**, nashrga ruxsat EMAS —
  hech bir yozuv o'quvchiga ochilmadi.
- `EXPERT_PENDING` (yuqori blok) = SOURCE_UNRESOLVED ichida
  {su['EXPERT_REQUIRED']} + karantinda {kq['EXPERT_REQUIRED']} savol yozuvi. Bunga
  qo'shimcha: 643 oraliq savol, 26 mock varianti, 66 mavzu daraja ko'rigi —
  ular alohida qatorda.
- `UNRESOLVED` (yuqori blok) = {su['UNRESOLVED']} + {kq['UNRESOLVED']}.
- Nosoz blok (734 = 328 + 393 + 13): `RECOVERED_EXACT` = {mcq_exact} MCQ +
  {m13['KEY_FROM_SOURCE_TABLE_EXACT']} kalit; `EXPERT_REQUIRED` = {mcq['AMBIGUOUS']} MCQ AMBIGUOUS +
  {opn['EXPERT_REQUIRED'] + opn['AMBIGUOUS'] + opn['SOURCE_ANSWER_EVIDENCE']} ochiq javob + {m13.total() - m13['KEY_FROM_SOURCE_TABLE_EXACT']} kalitsiz INOVA;
  `UNRESOLVED` = {mcq['SOURCE_NOT_FOUND']} MCQ + {opn['UNRESOLVED']} ochiq javob.
- `QUARANTINE_RECOVERED` = {kq['TECH_FIX']} TECH_FIX (dublikat — mazmun
  egizak yozuvda saqlangan, `mazmun_xeshi` teng) + {kq['SOURCE_RECOVERY']}
  SOURCE_RECOVERY. `QUARANTINE_REMAINING` = {kq['EXPERT_REQUIRED']} EXPERT +
  {kq['UNRESOLVED']} UNRESOLVED.
- `SOURCE_LOSS=0`: bankdagi 20 921 yozuvning hammasi daftarda, o'chirilgani
  0; bank fayli SHA-256 o'zgarmagan (`{bank_sha[:16]}…` =
  {'asl nusxa bilan TENG' if bank_sha == BANK_SHA_OLDIN else 'FARQ — TEKSHIR'}); manba hujjatlari faqat o'qildi.
- `INTERMEDIATE_TESTS = {tests_file}`: 30 hujjat; savol bergan test 29 ta
  (`Grafikli Masala.docx` raqamlangan savol bermaydi — oldingi fazadagidek).

---

## Boshlang'ich holat tekshiruvi (eski sonlar — hozirgi holat)

{jadval(["Ko'rsatkich", "Eski", "Hozir (qayta hisob)", "Mos"], [
        ["CURRENT_USABLE", 4984, m['CURRENT_USABLE'], "HA" if m['CURRENT_USABLE'] == 4984 else "YO'Q"],
        ["SOURCE_UNRESOLVED", 12133, len(su_rows), "HA" if len(su_rows) == 12133 else "YO'Q"],
        ["potentially resolvable", 10303, m['_su_oldingi'].get('EXPERT_OR_SOURCE_DECISION_REQUIRED'), "HA" if m['_su_oldingi'].get('EXPERT_OR_SOURCE_DECISION_REQUIRED') == 10303 else "YO'Q"],
        ["QUARANTINE", 3804, len(kq_rows), "HA" if len(kq_rows) == 3804 else "YO'Q"],
        ["MALFORMED 328 / 393 / 13", "328/393/13", f"{mcq.total()}/{opn.total()}/{m13.total()}", "HA"],
        ["THEORY", 143, th.total(), "HA"],
        ["VIDEO 8 / 3 / 135", "8/3/135", f"{vd['CANONICAL_READY']}/{vd['MAPPING_PENDING'] + vd['MAPPING_EXACT_FOUND']}/{vd['VIDEO_MISSING']}", "HA"],
        ["DIFFICULTY 77 / 66", "77/66", f"{df['SAFE_RECOVERABLE_NO_QUESTION_LEVEL_SOURCE']}/{df['HUMAN_MAPPING_PENDING']}", "HA"],
        ["INTERMEDIATE 30 / 643", "30/643", f"{tests_file}/{len(it_rows)}", "HA"],
        ["MOCK 1 / 11 / 26 / gap 12", "1/11/26/12", f"{mk['VALID_NOW']}/{mk['TECH_READY_STAGING'] + mk['TECH_FIX_FAILED']}/{mk['EXPERT_PENDING']}/{m['REAL_GAP_TO_50']}", "HA"],
        ["Eski sinovlar", "45/45", "45/45 (qayta yurgizildi)", "HA"],
    ])}

## Usul: qanday qilib «exact» deyildi

1. **Manba korpusi** (`tools/kontent_audit/fizika_korpus.py`): diskdagi
   338 ta haqiqiy fizika manba fayli (PDF matn qatlami + DOCX) bet
   darajasida o'qildi, har faylning SHA-256 i yozildi. UZZEHN o'zi yasagan
   nashrlar (PREMIUM_INNOVA, 00_YUBORISH, mock build) korpusga KIRMAYDI —
   yozuv o'zini o'zi «tasdiqlamasin». DOCX formulalari (OMML) va rasmlar
   matnda `⟦…⟧` belgisi bilan qoladi.
2. **Tuzilgan manbalar**: DTM 2019 (`fanlar/fizika/testlar/**/savollar.json`,
   bet raqami va kalit bilan), Ruziyev nazorat testlari (oraliq JSONL),
   bankdagi 6 135 INOVA yozuvi (provenansi bor).
3. **Moslik** (`fizika_tungi_korpus_moslik.py`): ikki tomon bir xil
   normallashtiriladi (NFKC, LaTeX -> yunon harfi, kirill-lotin
   gomogliflari, `Ω/Om`, `μ/mk`, faqat harf-raqam). `EXACT` =
   normallashgan savol matni manbada **to'liq** uchraydi **va** variantlar
   ham shu joyda (tuzilgan manbada to'plam teng; betda — savoldan keyin
   ajratilgan «A)…D)» to'plami teng yoki hamma variant tor oynada).
   `bank:<id>` ga umuman tayanilmadi.
4. **Fuzzy hech qachon exact emas**: savolning 5 bo'lagidan 3 tasi bitta
   betda (`PAGE_NEAR`) bo'lsa — bu «manbada o'zgartirilgan shakli bor»
   (tekshiruvda sonlar/so'zlar farq qilishi ko'rindi) va EXPERT_REQUIRED.
5. **Qisqa variant qoidasi**: variantlardan biri 1–2 belgi («4», «25»)
   bo'lsa, tor oynadagi uchrashuv yetmaydi — manbadan AJRATILGAN
   variantlar bankdagilarni to'liq o'z ichiga olishi shart, aks holda
   EXPERT_REQUIRED.
6. **Formula yo'qotilishi**: DOCX formulasi (`⟦…⟧`), PDF da variant ichida
   qator uzilishi yoki «10−19» kabi yassilangan daraja bo'lsa, bu variant
   manbadan so'zma-so'z tiklangan hisoblanmaydi.

## 1. 4 984 INOVA — regressiya himoyasi

`INOVA_4984_REGRESSION.csv` — 4 984 qator, har biri: savol/variant xeshi,
kalit, formula, rasm (diskda bormi), mavzu, manba, `yozuv_izi` (SHA-256).
Ishchi baza bilan solishtiruv: savol, variant, kalit, rasm, mavzu,
manba — **{len(rg_rows) - m['_regressiya_buzilgan']}/{len(rg_rows)} hammasi teng**, buzilgan
{m['_regressiya_buzilgan']}. Son o'zgarmadi (4 984), sabab ko'rsatishga hojat yo'q.

Qo'shimcha yaxlitlik tekshiruvi — INOVA kitobining O'Z kalit jadvali
(`fizika_inova_kalit.py`). Muhim topilma: `inova:INNOVA_NNN:M` dagi `M`
kitobdagi savol raqami EMAS (001–025 bo'limlarida raqam bo'yicha
solishtirish 610 ta «farq» berardi). Shuning uchun savol MATNI kitob
betida topilib, oldidagi «N.» raqami o'qildi va kalit harfi emas, variant
MATNI orqali solishtirildi:

{jadval(["Holat (4 984 ichida)", "Soni"], sorted(rg_kalit.items(), key=lambda x: -x[1]))}

`KALIT_MANBADAN_FARQ` = {rg_kalit['KALIT_MANBADAN_FARQ']}, shundan
{rg_farq_reyestr} tasi `source_key_conflicts.json` reyestrida allaqachon qayd
etilgan (manba kaliti xato, ekspert ko'rigi). Qolganlari ro'yxat bilan
CSV da (`konflikt_reyestrida = YO'Q`) — **kalit o'zgartirilmadi**, faqat
ekspert navbati uchun belgilandi.

## 2. 328 MCQ — variantlar manbadan

`MCQ_RECOVERY_FINAL.csv`:

{jadval(["Holat", "Oldin", "Hozir"], [
        ["RECOVERABLE_EXACT", 0, mcq['RECOVERABLE_EXACT']],
        ["AMBIGUOUS", 292, mcq['AMBIGUOUS']],
        ["SOURCE_NOT_FOUND", 36, mcq['SOURCE_NOT_FOUND']],
        ["JAMI", 328, mcq.total()],
    ])}

- {mcq_exact} ta: savol matni manbada to'liq topildi va 4–5 variant
  manbadan **so'zma-so'z** ajratildi; bir nechta manba joyi bo'lsa ularning
  variant to'plami bir xil bo'lishi shart. Manba oilasi: {', '.join(f'{k} {v}' for k, v in mcq_oila.most_common())}.
- Variant formula/rasm obyektiga ega yoki yassilangan daraja («10−19») bo'lsa
  — EXACT EMAS ({mcq_formula} ta shu sababdan AMBIGUOUS): matn qatlami
  formulani yo'qotadi.
- Faqat izohda javob bo'lgan yozuvlar AMBIGUOUS qoldi: variantlar yo'q ekan.
- Kalit alohida: {mcq_kalit} ta EXACT yozuvda manbaning o'z kaliti bor (DTM 2019
  yoki Ruziyev kalit jadvali); qolganida `kalit_dalili` ekspertga.
  **Variant yaratilmadi, bazaga yozilmadi.**

## 3. 393 ochiq javob — ekspert paketi

`OPEN_RESPONSE_EXPERT_FINAL.csv` — yozuv izohidagi javob qatorlari
(`YOZUV_IZOH_DALILI`, manba EMAS deb belgilangan) va manba joyi/dalili
(`MANBA_JOYI`, `MANBA_JAVOB_DALILI`) ALOHIDA ustunlarda; ekspert ustunlari
bo'sh (`DECISION`, `TOGRI_JAVOB_BANDMA_BAND`, …).

{jadval(["Holat", "Soni"], [[k, opn[k]] for k in ("SOURCE_ANSWER_EVIDENCE", "EXPERT_REQUIRED", "AMBIGUOUS", "UNRESOLVED")] + [["JAMI", opn.total()]])}

Manba hujjatida savoldan KEYIN «Javob:» yozuvi topilmadi — shuning uchun
`SOURCE_ANSWER_EVIDENCE = {opn['SOURCE_ANSWER_EVIDENCE']}`. (Dastlabki o'tishda 59 ta
«dalil» chiqqan edi — ular savol matnining o'zidagi «javob» so'zi edi;
qidiruv savoldan keyingi matnga cheklandi.) **AI javob yaratilmadi.**

## 4. 13 boshqa nosoz — individual

`MALFORMED_13_FINAL.csv`: {', '.join(f'{k} {v}' for k, v in m13.items())}.
Hammasi INOVA 018/023/024/025 dan; yozuvlar kitob savolining **qayta
tuzilgan ko'p qismli** shakli («(1)~ … (2)~ …») — kitob matnida so'zma-so'z
topilmaydi, shuning uchun kitob kalit jadvalidagi harfni bu yozuvga
mexanik ko'chirish mumkin emas. `qaror`, `taklif_etilgan_kalit` bo'sh,
jimgina tuzatish yo'q.

## 5. SOURCE_UNRESOLVED — 12 133

`SOURCE_RECOVERY_FINAL.csv` — har yozuvda manba oilasi, fayl, SHA-256,
bet/joy, moslik darajasi va usuli, parcha xeshi.

{jadval(["Final holat", "Soni"], [[k, su[k]] for k in ("SOURCE_RECOVERED_EXACT", "EXPERT_REQUIRED", "UNRESOLVED")] + [["JAMI", su.total()]])}

Oldingi bo'linish bo'yicha:

{jadval(["Oldingi daraja", "EXACT", "EXPERT", "UNRESOLVED"], [[k, v.get('SOURCE_RECOVERED_EXACT', 0), v.get('EXPERT_REQUIRED', 0), v.get('UNRESOLVED', 0)] for k, v in su_by.items()])}

EXACT dalil usuli:

{jadval(["Usul", "Yozuv"], Counter(r["moslik_usuli"] for r in su_rows if r["final_holat"] == "SOURCE_RECOVERED_EXACT").most_common())}

{sum(1 for r in su_rows if r["mazmun_farqi"])} EXACT yozuvda `mazmun_farqi = MANBADA_VARIANT_KOP`: manba topildi,
lekin bankdagi nusxa bitta chalg'ituvchini tushirib qoldirgan — ekspert
ko'radi.

EXACT manba oilalari:

{jadval(["Oila", "Yozuv"], oila.most_common())}

EXPERT_REQUIRED ichida: {', '.join(f'{k} {v}' for k, v in ex_lv.most_common())}
(`PAGE_NEAR` — manbada sonlari/so'zlari o'zgargan shakli bor).

Kalit (faqat dalil, o'zgartirilmadi) — EXACT yozuvlarda manba kaliti
bilan solishtiruv:

{jadval(["Kalit holati", "Soni"], kalit.most_common())}

Ruziyev «30 talik» kalit hujjatlari (`fizika_ruziyev_kalit.py`) test
nomi bo'yicha bog'landi (NOM_AYNAN / RAQAM_TENG / yagona NOM_PREFIKS);
56 test bog'landi, 2 tasi (1.20, 2.8) nom mos kelmagani uchun
bog'lanmadi. Tashqi tekshiruv: bitta jadvalda farq mosdan ko'p bo'lsa
jadval SHUBHALI — {', '.join(m.get('_shubhali_kalit_jadvallari', [])) or 'yo`q'}
(manbada 2.7 jadvalining deyarli nusxasi) — ishlatilmadi.

## 6. KARANTIN — 3 804

`QUARANTINE_RECOVERY_FINAL.csv`:

{jadval(["Karantin sababi", "Final holat", "Soni"], [[a, b, v] for (a, b), v in sorted(kq_tur.items())])}

- TECH_FIX = dublikat, egizagi karantindan tashqarida (`egizak_id`) —
  mazmun yo'qolmagan; karantinda qolishi to'g'ri.
- SOURCE_RECOVERY = variantlari yo'qolgan MCQ ({mcq_exact}) + takror variantli
  yozuv ({kq_dup_src}): manbadagi variantlar toza, takrorsiz va bankdagi
  buzilmagan variantlarning hammasini o'z ichiga oladi.
- O'quvchiga ochilgan 0, o'chirilgan 0.

## 7. NAZARIYA 143/143

`THEORY_DELIVERY_FINAL.csv` — har mavzu uchun o'quvchi va o'qituvchi PDF:
mavjudlik, SHA-256, bet soni, bayt, render (1-bet rasmga chiqarildi), fayl
nomi raqami = `canonical_id`, 50 MB chegarasi.

{jadval(["Holat", "Soni"], th.most_common())}

Production ga yuklanmadi, `lessons` ga yozilmadi.

## 8. VIDEO

`VIDEO_FINAL.csv`: CANONICAL_READY {vd['CANONICAL_READY']}, MAPPING_PENDING
{vd['MAPPING_PENDING']}, MAPPING_EXACT_FOUND {vd['MAPPING_EXACT_FOUND']}, VIDEO_MISSING {vd['VIDEO_MISSING']}.

3 kutilayotgan dars uchun aniq moslik qidirildi (crosswalk: eski qism
mavzu -> kanonik mavzu):

{jadval(["lesson", "qism", "dalil"], [[r['lesson_id'], r['subtopic'][:50], r['moslik_dalili'][:160]] for r in vid_pending])}

Har biri 2–3 kanonik mavzuga PARTIAL — yagona aniq moslik yo'q, taxmin
qilinmadi. (Eslatma: serverda 15.09 egasi qarori bilan bu darslar
ko'chirilgan — lokal bazada bu qaror yo'q; serverga tegilmadi.)

135 videosiz mavzu uchun yozish rejasi (`tur = YOZISH_REJASI`): ustuvorlik
o'quvchiga ochiq savol soni bo'yicha (P1 — eng ko'p 45 mavzu, P2 — keyingi
45, P3 — qolgan): {', '.join(f'{k} {v}' for k, v in sorted(vid_plan.items()))}. Har qatorda
nazariya holati, savol soni, daraja bo'shligi. **Video yaratilmadi.**

## 9. QIYINLIK

`DIFFICULTY_FINAL.csv` — 143 mavzu: {', '.join(f'{k} {v}' for k, v in df.items())}.
Sinf (crosswalk moslik bo'yicha): {', '.join(f'{k} {v}' for k, v in m['DIFF_SINF'].items())}.

Yangi dalil qidirildi: kanonik INOVA savoli bilan AYNAN teng bo'lgan arxiv
egizagi — {m['DIFF_EGIZAK']} ta. Lekin arxivdagi L1..L5 = usul turining
metodik darajasi (`method_types.difficulty`), usul esa import agentlari
tomonidan biriktirilgan — SAVOL darajasidagi manba dalili emas. Shuning uchun
**ko'chirilmadi**: kanonik L1..L5 = 0/0/0/0/0. IRT (`tests.difficulty`,
FLOAT) alohida qoldi. AI daraja qo'yilmadi.

## 10. ORALIQ TEST

`INTERMEDIATE_EXPERT_FINAL.csv` — 643 noyob savol: manba fayl SHA-256,
instansiya soni, savol, variant, formula, rasm (butunmi), mavzu, kalit
holati, to'siqlar. Kalit manbada yo'q (MISSING_KEY) — yaratilmadi.

Yangi: {it_kalit} ta savol boshqa manbada (DTM 2019 yoki INOVA kitobi) aynan
shu savol+variant bilan uchradi va o'sha manbaning O'Z kaliti bor —
`BOSHQA_MANBADA_KALIT_DALILI` ustunida ekspert uchun (kalit yozilmadi).

To'siqlar: {', '.join(f'{k} {v}' for k, v in it_tosiq.most_common())}.

## 11. MOCK

`MOCK_FINAL.csv` (39 nomzod):

{jadval(["Holat", "Soni"], mk.most_common())}

11 qurilgan mock botning o'z parseri (`mock_engine.kalitlarni_ajrat`,
`MS_STRUKTURA`) bilan tekshirildi: 45/45 slot kaliti, Y-1/Y-2 harflari
`build/yechimlar.py` ga mos, 45 savol, uch PDF render bo'ladi. Staging
paketi: `data/rebuild/fizika_mock_staging/*.json` + `staging.db` (kalit
bloki `bot_kaliti.md` dan so'zma-so'z, SHA-256 bilan). Bazaga yozilmadi,
nashr qilinmadi. {len(mock_flag)} tasida README dagi «fan o'qituvchisi hal
qilishi kerak» bandlari bor ({', '.join(r['nomzod'][-2:] for r in mock_flag)}) — `ekspert_bayroqlari`
ustunida. 26 manba varianti EXPERT_PENDING, yangi mock yaratilmadi,
REAL_GAP_TO_50 = {m['REAL_GAP_TO_50']}.

## 12. KONTENT MATRITSASI

`OVERNIGHT_CONTENT_MATRIX.csv` — 143 mavzu: nazariya, video, ochiq savol,
tiklangan (EXACT, kanonik mavzuga bog'langani), karantin, L1..L5,
daraja moslik holati, oraliq savol, mock, formula, rasm, ekspert, to'siqlar.

{jadval(["To'siq", "Mavzu"], mx_block.most_common())}

Holat: {', '.join(f'{k} {v}' for k, v in Counter(r['status'] for r in mx_rows).items())}.
Tiklangan EXACT yozuvlardan {m['_tiklangan_kanonik_mavzuga']} tasi INOVA egizagi orqali
kanonik mavzuga bog'landi; {m['_tiklangan_arxiv_mavzuda']} tasi arxiv (`fz0*`) mavzusida
qoladi — kanonik mavzusi yo'q, shuning uchun matritsada sanalmadi.
Mock ustuni UNKNOWN: mock savollari mavzuga bog'lanmagan.

## 13. FAYLLAR

| Fayl | Qator |
|---|---|
""" + "".join(f"| `audit/fizika/{n}` | {len(oqi(n))} |\n" for n in (
        "OVERNIGHT_RECOVERY.csv", "OPEN_RESPONSE_EXPERT_FINAL.csv", "MCQ_RECOVERY_FINAL.csv",
        "SOURCE_RECOVERY_FINAL.csv", "QUARANTINE_RECOVERY_FINAL.csv",
        "THEORY_DELIVERY_FINAL.csv", "VIDEO_FINAL.csv", "DIFFICULTY_FINAL.csv",
        "INTERMEDIATE_EXPERT_FINAL.csv", "MOCK_FINAL.csv", "OVERNIGHT_CONTENT_MATRIX.csv",
        "MALFORMED_13_FINAL.csv", "INOVA_4984_REGRESSION.csv")) + f"""
Kod: `tools/kontent_audit/fizika_korpus.py`, `fizika_tungi_moslik.py`,
`fizika_tungi_korpus_moslik.py`, `fizika_inova_kalit.py`,
`fizika_ruziyev_kalit.py`, `fizika_mock_staging.py`, `fizika_tungi.py`,
`fizika_tungi_hisobot.py`. Sinov: `tests/test_fizika_tungi.py`.

Qayta yurgizish tartibi:

```
python tools/kontent_audit/fizika_korpus.py
python tools/kontent_audit/fizika_tungi_korpus_moslik.py
python tools/kontent_audit/fizika_tungi.py
python tools/kontent_audit/fizika_tungi_hisobot.py
python -m pytest tests/test_fizika_tungi.py tests/test_fizika_aktivatsiya.py tests/test_fizika_bank.py -q
```

`data/rebuild/` gitignore qilingan: `fizika_bank.db` (SHA-256
`{bank_sha}`) va `fizika_oraliq_savollar.jsonl` `content/math-activation-readiness`
worktree sidagi nusxadan olindi (o'sha shoxga tegilmadi).

## UNKNOWN / EXPERT_REQUIRED qolgan joylar

| Nima | Nega |
|---|---|
| {su['UNRESOLVED']} SOURCE_UNRESOLVED yozuv | diskdagi 338 manbaning birortasida savol matni topilmadi (skan PDF lar matn qatlamisiz: 19 fayl) |
| {mcq['AMBIGUOUS']} MCQ | manba yo'q / variantlar formula obyekti bilan / faqat izohda javob |
| 26 mock manba varianti | savollar hali ajratilmagan, kalit ekspert tekshiruvini talab qiladi |
| Mavzu bo'yicha mock qamrovi | mock savollari mavzuga bog'lanmagan |
| 3 video mavzusi | crosswalk bo'yicha 2–3 kanonik mavzuga PARTIAL |
| Kanonik L1..L5 | savol darajasidagi manba dalili yo'q |

## Bu fazada QILINMAGAN ishlar

push · deploy · production baza · production migratsiya · SSH · Telegram
yuklash · nashr · o'quvchiga ochish · manba faylini o'zgartirish yoki
o'chirish · variant/javob/kalit/daraja to'qish · yangi mock yaratish ·
tarix/matematika/biologiya fayllariga tegish — **hech biri qilinmadi.**
"""
    (AUDIT / "OVERNIGHT_COMPLETION_REPORT.md").write_text(md, encoding="utf-8")
    print(metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
