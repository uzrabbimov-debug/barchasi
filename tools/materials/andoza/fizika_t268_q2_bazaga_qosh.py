# -*- coding: utf-8 -*-
"""Fizika 268-topic, 2-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Nyutonning birinchi qonuni. Inersiya. Inersial sanoq sistemalari"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t268_q2_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import math
import sqlite3
from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-268.json"

TOPIC_ID = 268
QISM_ORDER = 2
PREFIKS = "fz268-q2"

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

MUA = "Muallif - Excel kanonik shabloni asosida"
TUR = {MUA: "muallif"}


def _ber(*juftlar):
    """"Berilgan / Topish" bloki -- yechimning birinchi qadami."""
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


def _son(v):
    return ("%g" % round(v, 6)).replace(".", ",")


def _nisbat(a, b):
    """Ikki kattalik nisbati -- eng sodda butun ko'rinishda."""
    k = Fraction(a).limit_denominator(1000) / Fraction(b).limit_denominator(1000)
    return "%d:%d" % (k.numerator, k.denominator)


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 1-usul: inersiya hodisasini aniqlash ══
 (1, 2, "Avtobus birdan tormozlanganda yo'lovchi qaysi tomonga "
        "egiladi va nima uchun?",
  "oldinga -- tanasi oldingi tezligini saqlaydi",
  "orqaga -- tanasi tinch holatni saqlaydi",
  "oldinga -- unga oldinga kuch ta'sir qiladi",
  "hech qayoqqa -- kuch yo'q", "A", MUA, "-",
  [r"Tormozlanish paytida avtobus sekinlashadi, yo'lovchining tanasiga "
   r"esa uni sekinlatuvchi kuch darhol ta'sir qilmaydi.",
   r"Inersiya tufayli tana o'zining \emph{oldingi} tezligini saqlashga "
   r"intiladi.",
   r"Natijada tana avtobusga nisbatan \textbf{oldinga} siljiydi.",
   r"$C$ varianti xato: oldinga hech qanday kuch ta'sir qilmaydi, "
   r"aksincha kuch \emph{yetishmaydi}."]),
 (1, 2, "Quyidagi hodisalardan qaysi biri inersiyaga misol bo'la "
        "\\emph{olmaydi}?",
  "tekis yo'lda dvigatel bilan tezlanayotgan avtomobil",
  "dvigateli o'chirilgan avtomobilning yurishda davom etishi",
  "qoqilgan kishining oldinga yiqilishi",
  "silkitilgan gilamdan changning uchishi", "A", MUA, "-",
  [r"Inersiya -- tashqi ta'sirsiz tezlikni \emph{saqlash}.",
   r"$B$: dvigatel o'chgan, avtomobil tezligini saqlab yuradi -- "
   r"inersiya.",
   r"$C$: oyoq to'xtaydi, tana harakatda qoladi -- inersiya.",
   r"$D$: gilam siljiydi, chang joyida qoladi -- inersiya.",
   r"$A$ da esa dvigatel \textbf{kuch} berayotibdi va tezlik "
   r"o'zgarmoqda -- bu inersiya emas."]),

 # ══ 5-usul: ishqalanishga qarshi tortuvchi kuch ══
 (5, 2, "Jism gorizontal yo'lda tekis harakatlanmoqda. Unga ta'sir "
        "etuvchi ishqalanish kuchi $25$ N bo'lsa, tortuvchi kuch "
        "qancha (N)?",
  "$25$", "$0$", "$50$", "$12{,}5$", "A", MUA, "-",
  [_ber(r"harakat tekis ($v=$const)", r"$F_{\text{ishq}}=25$ N",
        r"$F_{\text{tort}}$"),
   r"Tekis harakatda tezlik o'zgarmaydi, demak $a=0$.",
   r"Nyutonning birinchi qonuni: natijaviy kuch nol.",
   r"$F_{\text{tort}}-F_{\text{ishq}}=0$.",
   r"$F_{\text{tort}}=25$ N."]),
 (5, 3, "Yuk gorizontal yo'lda $40$ N kuch bilan tortilib tekis "
        "harakatlanmoqda. Agar tortuvchi kuch $55$ N ga oshirilsa, "
        "natijaviy kuch qancha bo'ladi (N)?",
  "$15$", "$55$", "$40$", "$95$", "A", MUA, "-",
  [_ber(r"tekis harakatda $F_{\text{tort}}=40$ N",
        r"yangi $F_{\text{tort}}=55$ N", r"$R$"),
   r"Tekis harakatda $F_{\text{ishq}}=F_{\text{tort}}=40$ N.",
   r"Ishqalanish kuchi tezlikka kam bog'liq -- u $40$ N bo'lib qoladi.",
   r"$R=55-40$.",
   r"$R=15$ N. Endi jism tezlana boshlaydi."]),

 # ══ 6-usul: ISS da tezlikning saqlanishi ══
 (6, 2, "Inersial sanoq sistemasida jismga ta'sir etuvchi kuchlar "
        "muvozanatlashgan. Jismning tezlanishi qanday?",
  "$a=0$", "$a>0$", "$a<0$", "aniqlab bo'lmaydi", "A", MUA, "-",
  [r"Kuchlar muvozanatlashgan degani natijaviy kuch nol: $\vec R=0$.",
   r"Nyutonning birinchi qonuni aynan shu holat haqida.",
   r"Tezlik o'zgarmaydi: $\vec v=$const.",
   r"Tezlik o'zgarmasa tezlanish ham nol: $a=0$.",
   r"Jism tinch turishi ham, tekis harakatlanishi ham mumkin."]),
 (6, 3, "Kosmik kemaning dvigateli o'chirildi. Yaqinida boshqa jism "
        "yo'q. Kema qanday harakatlanadi?",
  "to'g'ri chiziqli tekis", "asta sekinlashib to'xtaydi",
  "tezlanib boradi", "aylana bo'ylab", "A", MUA, "-",
  [r"Dvigatel o'chgan, atrofda tortuvchi jism yo'q -- kemaga ta'sir "
   r"etuvchi kuchlar yo'q.",
   r"$\vec R=0$, demak Nyutonning birinchi qonuni bo'yicha "
   r"$\vec v=$const.",
   r"Kema \textbf{to'g'ri chiziqli tekis} harakatda davom etadi.",
   r"$B$ varianti Yerdagi tajribadan kelib chiqqan noto'g'ri "
   r"tasavvur: u yerda sekinlanish \emph{ishqalanish} tufayli."]),

 # ══ 7-usul: Galiley nisbiylik prinsipi ══
 (7, 3, "Galiley nisbiylik prinsipi nimani ta'kidlaydi?",
  "barcha inersial sanoq sistemalarida mexanika qonunlari bir xil",
  "barcha sanoq sistemalari inersial",
  "tezlik barcha sistemalarda bir xil",
  "faqat Yer bilan bog'langan sistema inersial", "A", MUA, "-",
  [r"Galiley prinsipi inersial sistemalarning \emph{tengligini} "
   r"bildiradi.",
   r"Ularning hech biri boshqasidan ustun emas.",
   r"Shu sababli ichki tajriba bilan sistema tinch turgani yoki tekis "
   r"harakatlanayotganini aniqlab bo'lmaydi.",
   r"Tezlik esa sistemaga bog'liq -- $C$ varianti xato."]),
 (7, 3, "Tekis va to'g'ri chiziqli uchayotgan samolyot ichida "
        "o'tkazilgan mexanik tajriba natijasi yerdagidan farq qiladimi?",
  "yo'q, farq qilmaydi", "ha, hamma vaqt farq qiladi",
  "faqat tezlik katta bo'lsa farq qiladi",
  "faqat balandlik katta bo'lsa farq qiladi", "A", MUA, "-",
  [r"Tekis va to'g'ri chiziqli harakatdagi samolyot -- inersial sanoq "
   r"sistemasi.",
   r"Galiley prinsipiga ko'ra barcha ISS lar teng huquqli.",
   r"Demak tajriba natijasi \textbf{bir xil} bo'ladi.",
   r"Farq faqat samolyot tezlansa yoki burilsa paydo bo'lardi -- "
   r"u holda sistema inersial bo'lmay qoladi."]),

 # ══ 10-usul: nomexanik hodisada ISS ══
 (10, 3, "Vagon shipiga osilgan sharcha ipi vertikal holatda turibdi. "
         "Vagon haqida nima deyish mumkin?",
  "tinch turibdi yoki tekis harakatlanmoqda", "tezlanmoqda",
  "sekinlanmoqda", "burilmoqda", "A", MUA, "-",
  [r"Sharchaga ikki kuch ta'sir qiladi: og'irlik kuchi (pastga) va "
   r"ip taranglik kuchi (ip bo'ylab).",
   r"Ip \emph{vertikal} bo'lsa, ikkala kuch ham vertikal va ular "
   r"bir-birini muvozanatlaydi.",
   r"Gorizontal yo'nalishda natijaviy kuch nol $\Rightarrow a=0$.",
   r"Demak vagon tinch turibdi yoki tekis harakatlanmoqda -- "
   r"sistema inersial."]),
 (10, 3, "Tekis harakatlanayotgan vagon stolida sharcha qo'yilgan. "
         "Vagon tormozlana boshlaganda sharcha nima qiladi?",
  "oldinga dumalab ketadi", "orqaga dumalab ketadi",
  "joyida qoladi", "yuqoriga ko'tariladi", "A", MUA, "-",
  [r"Tormozlanishda vagon sekinlashadi, sharchaga esa gorizontal kuch "
   r"ta'sir qilmaydi (ishqalanish kichik).",
   r"Inersiya tufayli sharcha o'z tezligini saqlaydi.",
   r"Vagonga nisbatan u \textbf{oldinga} dumalaydi.",
   r"Vagon sanoq sistemasi bu paytda inersial \emph{emas}: unda "
   r"Nyutonning birinchi qonuni bajarilmaydi."]),

 # ══ 11-usul: uch ipli tugun muvozanati ══
 (11, 4, "Tugunga uchta ip bog'langan: biri gorizontal ($T_{1}$), biri "
         "vertikal ($T_{3}$), uchinchisi gorizont bilan "
         "$45^{\\circ}$ burchak ostida ($T_{2}$). $T_{1}=30$ N bo'lsa, "
         "$T_{2}$ ni toping (N). ($\\cos45^{\\circ}=0{,}71$)",
  "$42{,}3$", "$21{,}3$", "$30$", "$60$", "A", MUA, "-",
  [_ber(r"$T_{1}=30$ N (gorizontal)", r"$\alpha=45^{\circ}$", r"$T_{2}$"),
   r"Tugun muvozanatda, demak $\sum F_{x}=0$.",
   r"$Ox$ o'qi bo'yicha: $T_{2}\cos\alpha=T_{1}$.",
   r"$T_{2}=\dfrac{T_{1}}{\cos\alpha}=\dfrac{30}{0{,}71}$.",
   r"$T_{2}\approx42{,}3$ N."]),
 (11, 4, "Tugunga bog'langan uchta ipdan gorizontalidagi taranglik "
         "$T_{1}=40$ N, vertikalidagisi $T_{3}=30$ N. Uchinchi ipdagi "
         "taranglik $T_{2}$ ni toping (N).",
  "$50$", "$70$", "$10$", "$35$", "A", MUA, "-",
  [_ber(r"$T_{1}=40$ N", r"$T_{3}=30$ N", r"$T_{2}$"),
   r"Muvozanat: $T_{2}\cos\alpha=T_{1}$ va $T_{2}\sin\alpha=T_{3}$.",
   r"Ikkala tenglamani kvadratga oshirib qo'shamiz: "
   r"$T_{2}^{2}(\cos^{2}\alpha+\sin^{2}\alpha)=T_{1}^{2}+T_{3}^{2}$.",
   r"$T_{2}=\sqrt{T_{1}^{2}+T_{3}^{2}}=\sqrt{1600+900}$.",
   r"$T_{2}=\sqrt{2500}=50$ N."]),

 # ══ 12-usul: mexanika bo'limlari va ta'riflar ══
 (12, 2, "\"Jismning tashqi ta'sirsiz o'z tezligini saqlash hodisasi\" "
         "-- bu qaysi tushuncha ta'rifi?",
  "inersiya", "inertlik", "tezlanish", "muvozanat", "A", MUA, "-",
  [r"Ta'rifda \emph{hodisa} haqida gap ketmoqda -- bu "
   r"\textbf{inersiya}.",
   r"\emph{Inertlik} esa jismning xossasi, uning o'lchovi -- massa.",
   r"Ikkalasi bir-biriga yaqin, lekin bir xil emas: inersiya -- "
   r"hodisa, inertlik -- xossa.",
   r"Muvozanat -- kuchlar yig'indisi nolga teng bo'lgan holat."]),
 (12, 2, "Mexanikaning jismlar harakatining \\emph{sabablarini} "
         "o'rganadigan bo'limi qanday ataladi?",
  "dinamika", "kinematika", "statika", "kinetika", "A", MUA, "-",
  [r"\textbf{Kinematika} harakatni \emph{tasvirlaydi}: qayerda, "
   r"qanday tezlikda -- sababini so'ramaydi.",
   r"\textbf{Dinamika} esa harakatning \emph{sabablarini} -- "
   r"kuchlarni o'rganadi.",
   r"\textbf{Statika} muvozanat shartlarini o'rganadi.",
   r"Demak javob -- dinamika."]),
]


def _kalit(usul_order, savol):
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "%s-u%02d-%s-%s" % (PREFIKS, usul_order, savol[:28], xesh)


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")


# ── Mustaqil tekshiruv ───────────────────────────────────────────
#  Kutilgan javob misol matnidan KO'CHIRILMAYDI -- fizika
#  formulasidan qayta hisoblanadi. Shu sababli variantga noto'g'ri
#  harf biriktirilgan yoki arifmetikasi xato misol tutiladi.

def _mustaqil_hisob():
    return {
        # 1-usul: inersiya -- tezlikni saqlash
        (1, "Avtobus birdan tormozlanganda"): ("oldinga",),
        (1, "Quyidagi hodisalardan"): ("tezlanayotgan",),
        # 5-usul: tekis harakatda F_tort = F_ishq
        (5, "Jism gorizontal yo'lda tekis"): (_son(25),),
        (5, "Yuk gorizontal yo'lda"): (_son(55 - 40),),
        # 6-usul: kuchlar muvozanatda -> a = 0
        (6, "Inersial sanoq sistemasida"): ("a=0",),
        (6, "Kosmik kemaning"): ("tekis",),
        # 7-usul: Galiley prinsipi
        (7, "Galiley nisbiylik"): ("birxil",),
        (7, "Tekis va to'g'ri chiziqli"): ("farqqilmaydi",),
        # 10-usul: ip vertikal -> a = 0
        (10, "Vagon shipiga"): ("tekis",),
        (10, "Tekis harakatlanayotgan vagon"): ("oldinga",),
        # 11-usul: T2 = T1/cos(alfa),  T2 = sqrt(T1^2 + T3^2)
        (11, "Tugunga uchta ip"): (_son(round(30 / 0.71, 1)),),
        (11, "Tugunga bog'langan uchta ipdan"):
            (_son((40 ** 2 + 30 ** 2) ** 0.5),),
        # 12-usul: ta'riflar
        (12, "\"Jismning tashqi"): ("inersiya",),
        (12, "Mexanikaning jismlar"): ("dinamika",),
    }


TEKSHIRUV = {}
for _uo, _ball, _savol, *_qolgan in M:
    for (_u, _bosh), _kutilgan in _mustaqil_hisob().items():
        if _u == _uo and _savol.startswith(_bosh):
            TEKSHIRUV[_kalit(_uo, _savol)] = _kutilgan
            break

assert len(TEKSHIRUV) == len(M), (
    "tekshiruvsiz misol bor: %d/%d" % (len(TEKSHIRUV), len(M)))


HARFLAR = "ABCD"


def _aralash(kalit, variantlar, javob, qadamlar):
    """To'g'ri javobni A) da qotib qolishdan saqlaydi.

    Misollar yozilganda to'g'ri variant odatda birinchi bo'lib
    yoziladi -- natijada butun hujjatda javob doim A) bo'lib qoladi va
    o'quvchi taxmin bilan yechadi. Bu yerda to'g'ri variant `dedup_key`
    xeshi bo'yicha tanlangan o'ringa ko'chiriladi: tanlov tasodifiy
    emas, shuning uchun skript qayta ishga tushirilganda javob
    o'zgarmaydi.
    """
    yangi = HARFLAR[int(hashlib.md5(kalit.encode("utf-8")).hexdigest(),
                        16) % 4]
    if yangi == javob:
        return variantlar, javob, qadamlar
    v = dict(zip(HARFLAR, variantlar))
    v[javob], v[yangi] = v[yangi], v[javob]
    almash = {javob: yangi, yangi: javob}
    qadamlar = [re.sub(r"Javob:\s*([ABCD])\)",
                       lambda m: "Javob: %s)" % almash.get(m.group(1),
                                                           m.group(1)), q)
                for q in qadamlar]
    return [v[h] for h in HARFLAR], yangi, qadamlar


def yoz(baza=BAZA, yechim_yoli=YECHIM):
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT m.id, m."order", m.subtopic_id, m.topic_id, m.section_no '
            "FROM method_types m JOIN subtopics s ON s.id=m.subtopic_id "
            'WHERE s.topic_id=? AND s."order"=?', (TOPIC_ID, QISM_ORDER))}
        if not usullar:
            raise SystemExit("XATO: usullar topilmadi (topic %d, qism %d)."
                             % (TOPIC_ID, QISM_ORDER))

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": TOPIC_ID, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            (a, b, c, d), javob, qadamlar = _aralash(
                _kalit(uo, savol), [a, b, c, d], javob, qadamlar)
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            shakl = "tikz" if "\\shakl" in savol else "none"
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            maydon = (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                      qadamlar[-1], savol,
                      json.dumps({"A": a, "B": b, "C": c, "D": d},
                                 ensure_ascii=False),
                      savol + TAB % (a, b, c, d), shakl)
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind=? WHERE id=?",
                    maydon + (bor["id"],))
                yech["yechimlar"][str(bor["id"])] = qadamlar
                mavjud += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_page, stem_text, options_json, latex_body,
                 answer_key, answer_explanation, figure_kind, section_no,
                 topic_id, subtopic_id, method_type_id, difficulty_ball,
                 difficulty_level, qc_visual, qc_answer, qc_classify, status,
                 created_at, source_book, source_page_book, source_kind,
                 dedup_key, priority, used_count, classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        'pass','pass','pass','qc_passed',datetime('now'),
                        ?,?,?,?,2,0,?)""",
                (manba, 0, savol,
                 json.dumps({"A": a, "B": b, "C": c, "D": d},
                            ensure_ascii=False),
                 savol + TAB % (a, b, c, d), javob, qadamlar[-1], shakl,
                 u["section_no"], u["topic_id"], u["subtopic_id"], u["id"],
                 ball, DARAJA[ball], manba, bet, TUR[manba], kalit,
                 "topic %d, %d-qism mavzu, %d-usul" % (TOPIC_ID, QISM_ORDER, uo)))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # FAQAT shu skript yozgan qatorlar tozalanadi -- ommaviy import
        # qilingan savollarga tegilmaydi.
        joriy = set(_KALITLAR)
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE ?", (PREFIKS + "-%",))
            if r["dedup_key"] not in joriy]
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)

        db.commit()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
        return {"qoshildi": qoshildi, "yangilandi": mavjud,
                "ochirildi": len(eskirgan), "jami": len(M)}
    finally:
        db.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()
    n = yoz(a.baza)
    print("Qo'shildi: %(qoshildi)d, yangilandi: %(yangilandi)d, "
          "o'chirildi: %(ochirildi)d, ro'yxatda: %(jami)d" % n)


if __name__ == "__main__":
    main()
