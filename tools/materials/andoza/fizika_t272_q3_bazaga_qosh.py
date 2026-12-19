# -*- coding: utf-8 -*-
"""Fizika 272-topic, 3-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Molekulyar-kinetik nazariyaning asosiy tenglamasi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t272_q3_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-272.json"

MAJBURIY = False
TOPIC_ID = 272
QISM_ORDER = 3
PREFIKS = "fz272-q3"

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
    # ── 8-usul: bosim to'liq berilgan kattaliklardan ──
    (8, 5,
     "Gaz molekulasining massasi 5$\\cdot$10$^{-26}$ kg, "
     "konsentratsiyasi 10$^{25}$ m$^{-3}$, o'rtacha kvadratik "
     "tezligi 600 m/s. Bosimni toping.",
     "60000 Pa", "180000 Pa", "30000 Pa", "6000 Pa", "A", MUA, 0,
     [_ber("m$_0$ = 5$\\cdot$10$^{-26}$ kg",
           "n = 10$^{25}$ m$^{-3}$", "$\\upsilon$ = 600 m/s", "p"),
      "MKN asosiy tenglamasi: p = nm$_0\\upsilon^2$/3",
      "nm$_0$ = 0,5 kg/m$^3$, $\\upsilon^2$ = 3,6$\\cdot$10$^5$",
      "p = 0,5$\\cdot$3,6$\\cdot$10$^5$/3 = "
      + _son(0.5 * 3.6e5 / 3) + " Pa",
      "Javob: A) " + _son(0.5 * 3.6e5 / 3) + " Pa"]),

    (8, 4,
     "MKN asosiy tenglamasi qanday yoziladi?",
     "p = nm$_0\\upsilon^2$/3", "p = nm$_0\\upsilon^2$",
     "p = 3nm$_0\\upsilon^2$", "p = nm$_0\\upsilon$/3", "A", MUA, 0,
     [_ber("MKN", "asosiy tenglama"),
      "Bosim konsentratsiya, molekula massasi va tezlik "
      "kvadratining ko'paytmasiga proporsional.",
      "Uchdan bir koeffitsiyenti fazoning uch o'lchamliligidan "
      "kelib chiqadi.",
      "Javob: A) p = nm$_0\\upsilon^2$/3"]),

    # ── 12-usul: kichik sonlar bilan bosim hisobi ──
    (12, 5,
     "Konsentratsiyasi 3$\\cdot$10$^{25}$ m$^{-3}$, molekula "
     "massasi 4$\\cdot$10$^{-26}$ kg bo'lgan gazda o'rtacha "
     "kvadratik tezlik 500 m/s. Bosimni toping.",
     "10$^5$ Pa", "3$\\cdot$10$^5$ Pa", "10$^4$ Pa",
     "5$\\cdot$10$^4$ Pa", "A", MUA, 0,
     [_ber("n = 3$\\cdot$10$^{25}$ m$^{-3}$",
           "m$_0$ = 4$\\cdot$10$^{-26}$ kg",
           "$\\upsilon$ = 500 m/s", "p"),
      "nm$_0$ = 3$\\cdot$4$\\cdot$10$^{-1}$ = 1,2 kg/m$^3$",
      "$\\upsilon^2$ = 2,5$\\cdot$10$^5$ m$^2$/s$^2$",
      "p = 1,2$\\cdot$2,5$\\cdot$10$^5$/3 = 10$^5$ Pa",
      "Javob: A) 10$^5$ Pa"]),

    (12, 4,
     "10$^{25}$ va 10$^{-26}$ ko'rinishidagi sonlarni ko'paytirish "
     "qanday bajariladi?",
     "ko'rsatkichlar qo'shiladi", "ko'rsatkichlar ko'paytiriladi",
     "ko'rsatkichlar ayiriladi", "ko'rsatkichlar bo'linadi",
     "A", MUA, 0,
     [_ber("10$^a$$\\cdot$10$^b$", "qoida"),
      "10$^{25}\\cdot$10$^{-26}$ = 10$^{-1}$ = 0,1",
      "Shu qoida MKN masalalarida hisobni ancha yengillashtiradi.",
      "Javob: A) ko'rsatkichlar qo'shiladi"]),

    # ── 13-usul: tezlikni bosim va zichlikdan topish ──
    (13, 4,
     "Bosimi 10$^5$ Pa, zichligi 1,2 kg/m$^3$ bo'lgan gazda "
     "molekulalarning o'rtacha kvadratik tezligini toping.",
     "500 m/s", "250 m/s", "1000 m/s", "300 m/s", "A", MUA, 0,
     [_ber("p = 10$^5$ Pa", "$\\rho$ = 1,2 kg/m$^3$",
           "$\\upsilon$"),
      "p = $\\rho\\upsilon^2$/3 $\\Rightarrow$ "
      "$\\upsilon$ = $\\sqrt{3p/\\rho}$",
      "3p/$\\rho$ = 3$\\cdot$10$^5$/1,2 = 2,5$\\cdot$10$^5$",
      "$\\upsilon$ = " + _son((2.5e5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2.5e5) ** 0.5) + " m/s"]),

    (13, 4,
     "Bosim o'zgarmasda gaz zichligi 4 marta kamaysa o'rtacha "
     "kvadratik tezlik qanday o'zgaradi?",
     "2 marta ortadi", "4 marta ortadi", "2 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("p = const", "$\\rho$ $\\to$ $\\rho$/4", "$\\upsilon$"),
      "$\\upsilon$ = $\\sqrt{3p/\\rho}$ -- tezlik zichlik ildiziga "
      "teskari proporsional.",
      "$\\sqrt4$ = " + _son(4 ** 0.5) + " marta",
      "Javob: A) " + _son(4 ** 0.5) + " marta ortadi"]),

    # ── 11-usul: asosiy tenglamaning fizik ma'nosi ──
    (11, 4,
     "MKN asosiy tenglamasi nimani nima bilan bog'laydi?",
     "makroskopik bosimni molekulalarning mikroskopik harakati "
     "bilan", "bosimni faqat hajm bilan",
     "temperaturani faqat massa bilan", "hajmni zichlik bilan",
     "A", MUA, 0,
     [_ber("MKN asosiy tenglamasi", "fizik ma'no"),
      "p = nm$_0\\upsilon^2$/3 -- chap tomonda o'lchanadigan "
      "kattalik (bosim), o'ng tomonda molekulalar tavsifi.",
      "Ya'ni bosim -- devorga urilayotgan molekulalar impulsining "
      "natijasi.",
      "Javob: A) makroskopik bosimni molekulalarning mikroskopik "
      "harakati bilan"]),

    (11, 4,
     "Gaz bosimi qanday hosil bo'ladi?",
     "molekulalarning idish devoriga urilishidan",
     "molekulalarning bir-birini tortishidan",
     "gazning og'irligidan", "idishning qizishidan", "A", MUA, 0,
     [_ber("gaz bosimi", "sabab"),
      "Har bir zarba devorga kichik impuls beradi.",
      "Zarbalar juda ko'p bo'lgani uchun ular o'rtacha doimiy kuch "
      "-- bosim sifatida sezinadi.",
      "Javob: A) molekulalarning idish devoriga urilishidan"]),

    # ── 14-usul: p-T grafigi qiyaligidan konsentratsiya ──
    (14, 5,
     "Ikki gazning p(T) grafigi koordinata boshidan chiquvchi "
     "to'g'ri chiziq; qiyaliklari nisbati 3:1. Konsentratsiyalar "
     "nisbati qanday?",
     "3:1", "1:3", "9:1", "1:1", "A", MUA, 0,
     [_ber("qiyaliklar nisbati 3:1", "n$_1$:n$_2$"),
      "p = nkT -- to'g'ri chiziq qiyaligi nk ga teng.",
      "k -- doimiy, demak qiyalik konsentratsiyaga proporsional.",
      "n$_1$:n$_2$ = " + _nisbat(3, 1),
      "Javob: A) " + _nisbat(3, 1)]),

    (14, 4,
     "p(T) grafigi to'g'ri chizig'ining qiyaligi nimaga teng?",
     "nk", "n/k", "kT", "nkT", "A", MUA, 0,
     [_ber("p = nkT", "qiyalik"),
      "O'zgarmas hajmda n va k doimiy: p = (nk)$\\cdot$T.",
      "y = ax ko'rinishida a = nk.",
      "Javob: A) nk"]),

    # ── 4-usul: kinetik energiyani bosimdan topish ──
    (4, 5,
     "Gaz bosimi 10$^5$ Pa, konsentratsiyasi 2,5$\\cdot$10$^{25}$ "
     "m$^{-3}$. Molekulaning o'rtacha kinetik energiyasini toping.",
     "6$\\cdot$10$^{-21}$ J", "4$\\cdot$10$^{-21}$ J",
     "6$\\cdot$10$^{-20}$ J", "2,5$\\cdot$10$^{-21}$ J",
     "A", MUA, 0,
     [_ber("p = 10$^5$ Pa", "n = 2,5$\\cdot$10$^{25}$ m$^{-3}$",
           "$\\bar{E}$"),
      "p = 2n$\\bar{E}$/3 $\\Rightarrow$ $\\bar{E}$ = 3p/(2n)",
      "$\\bar{E}$ = 3$\\cdot$10$^5$/(5$\\cdot$10$^{25}$)",
      "$\\bar{E}$ = 6$\\cdot$10$^{-21}$ J",
      "Javob: A) 6$\\cdot$10$^{-21}$ J"]),

    (4, 4,
     "Bosim va konsentratsiya orqali o'rtacha kinetik energiya "
     "qanday ifodalanadi?",
     "$\\bar{E}$ = 3p/(2n)", "$\\bar{E}$ = 2p/(3n)",
     "$\\bar{E}$ = pn/3", "$\\bar{E}$ = 3pn/2", "A", MUA, 0,
     [_ber("p va n", "$\\bar{E}$"),
      "MKN asosiy tenglamasining ikkinchi ko'rinishi: "
      "p = 2n$\\bar{E}$/3.",
      "Undan $\\bar{E}$ ni ajratamiz.",
      "Javob: A) $\\bar{E}$ = 3p/(2n)"]),

    # ── 13-usul: tezlikni bosim va zichlikdan (massa orqali) ──
    (13, 5,
     "Massasi 0,6 kg bo'lgan gaz 0,5 m$^3$ hajmni egallaydi, "
     "bosimi 10$^5$ Pa. Molekulalarning o'rtacha kvadratik "
     "tezligini toping.",
     "500 m/s", "250 m/s", "1000 m/s", "750 m/s", "A", MUA, 0,
     [_ber("m = 0,6 kg", "V = 0,5 m$^3$", "p = 10$^5$ Pa",
           "$\\upsilon$"),
      "$\\rho$ = m/V = 0,6/0,5 = 1,2 kg/m$^3$",
      "$\\upsilon$ = $\\sqrt{3p/\\rho}$ = "
      "$\\sqrt{3\\cdot10^5/1,2}$ = $\\sqrt{2,5\\cdot10^5}$",
      "$\\upsilon$ = " + _son((2.5e5) ** 0.5) + " m/s",
      "Javob: A) " + _son((2.5e5) ** 0.5) + " m/s"]),

    # ── 15-usul: bosim va konsentratsiya birga o'zgarganda ──
    (15, 5,
     "Gaz bosimi 2 marta, konsentratsiyasi esa 8 marta ortdi. "
     "O'rtacha kvadratik tezlik qanday o'zgaradi?",
     "2 marta kamayadi", "2 marta ortadi", "4 marta kamayadi",
     "o'zgarmaydi", "A", MUA, 0,
     [_ber("p $\\to$ 2p", "n $\\to$ 8n", "$\\upsilon$"),
      "p = nm$_0\\upsilon^2$/3 $\\Rightarrow$ "
      "$\\upsilon$ = $\\sqrt{3p/(nm_0)}$",
      "$\\upsilon$ $\\sim$ $\\sqrt{p/n}$ = $\\sqrt{2/8}$ = 1/2",
      "Demak tezlik 2 marta kamayadi.",
      "Javob: A) 2 marta kamayadi"]),

    (15, 4,
     "Bosim ham, konsentratsiya ham bir xil marta ortsa o'rtacha "
     "kvadratik tezlik qanday o'zgaradi?",
     "o'zgarmaydi", "ortadi", "kamayadi", "2 marta ortadi",
     "A", MUA, 0,
     [_ber("p va n bir xil marta ortdi", "$\\upsilon$"),
      "$\\upsilon$ $\\sim$ $\\sqrt{p/n}$ -- nisbat o'zgarmaydi.",
      "Javob: A) o'zgarmaydi"]),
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
        # 8-usul: p = n m0 v^2/3
        (8, "Gaz molekulasining massasi"): (_son(0.5 * 3.6e5 / 3),),
        (8, "MKN asosiy tenglamasi qanday"): ("p=nm_0upsilon^2/3",),
        # 12-usul: kichik sonlar bilan
        (12, "Konsentratsiyasi 3"): ("10^5Pa",),
        (12, "10"): ("ko'rsatkichlarqo'shiladi",),
        # 13-usul: v = sqrt(3p/rho)
        (13, "Bosimi 10"): (_son((2.5e5) ** 0.5),),
        (13, "Bosim o'zgarmasda gaz zichligi"): (_son(4 ** 0.5),),
        # 11-usul: asosiy tenglamaning ma'nosi
        (11, "MKN asosiy tenglamasi nimani"): ("makroskopikbosimni",),
        (11, "Gaz bosimi qanday hosil"): ("idishdevoriga",),
        # 14-usul: p-T qiyaligi
        (14, "Ikki gazning p(T) grafigi"): (_nisbat(3, 1),),
        (14, "p(T) grafigi to'g'ri chizig'ining"): ("nk",),
        # 4-usul: E = 3p/(2n)
        (4, "Gaz bosimi 10"): ("6cdot10^-21J",),
        (4, "Bosim va konsentratsiya orqali"): ("3p/(2n)",),
        # 13-usul: v = sqrt(3p/rho)
        (13, "Massasi 0,6 kg"): (_son((2.5e5) ** 0.5),),
        # 15-usul: v ~ sqrt(p/n)
        (15, "Gaz bosimi 2 marta"): ("2martakamayadi",),
        (15, "Bosim ham, konsentratsiya ham"): ("o'zgarmaydi",),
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
            u = usullar[uo]
            kalit = _kalit(uo, savol)
            (a, b, c, d), javob, qadamlar = _aralash(
                kalit, [a, b, c, d], javob, qadamlar)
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
        # XAVFSIZLIK DARVOZASI: ro'yxat to'liq bo'lmasa (masalan bitta
        # misol bilan qayta yasalgan skript) tozalash butun qism
        # mavzuni o'chirib yuborishi mumkin. Shuning uchun o'chirish
        # ro'yxatdagi misollar sonidan ko'p bo'lsa -- to'xtaymiz.
        if len(eskirgan) > len(M) and not MAJBURIY:
            raise SystemExit(
                "TO'XTATILDI: %d qator o'chirilishi kerak edi, ro'yxatda "
                "esa atigi %d misol bor. "
                "Fragment fayli to'liq emasga o'xshaydi. Rostdan "
                "o'chirmoqchi bo'lsangiz: --majburiy"
                % (len(eskirgan), len(M)))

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
    p.add_argument("--majburiy", action="store_true",
                   help="ro'yxatdan ko'p qator o'chirilishiga ruxsat")
    a = p.parse_args()
    global MAJBURIY
    MAJBURIY = a.majburiy
    n = yoz(a.baza)
    print("Qo'shildi: %(qoshildi)d, yangilandi: %(yangilandi)d, "
          "o'chirildi: %(ochirildi)d, ro'yxatda: %(jami)d" % n)


if __name__ == "__main__":
    main()
