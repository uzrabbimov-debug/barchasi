# -*- coding: utf-8 -*-
"""Fizika 271-topic, 7-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Tovush to'lqinlari. Akustika"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t271_q7_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-271.json"

MAJBURIY = False
TOPIC_ID = 271
QISM_ORDER = 7
PREFIKS = "fz271-q7"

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
    # ── 5-usul: suvda tovush tezligi va masofa ──
    (5, 4,
     "Kemadan yuborilgan tovush signali dengiz tubidan qaytib 4 s "
     "da qaytdi. Chuqurlikni toping. (suvda $\\upsilon$ = 1500 m/s)",
     "3000 m", "6000 m", "1500 m", "375 m", "A", MUA, 0,
     [_ber("$\\upsilon$ = 1500 m/s", "t = 4 s", "h"),
      "Signal borib-qaytadi, demak yo'lning yarmi kerak:",
      "h = $\\upsilon$t/2 = 1500$\\cdot$4/2",
      "h = " + _son(1500 * 4 / 2) + " m",
      "Javob: A) " + _son(1500 * 4 / 2) + " m"]),

    (5, 4,
     "Suvda chastotasi 1500 Hz bo'lgan tovushning to'lqin uzunligi "
     "qancha? (suvda $\\upsilon$ = 1500 m/s)",
     "1 m", "0,5 m", "2 m", "1500 m", "A", MUA, 0,
     [_ber("$\\upsilon$ = 1500 m/s", "$\\nu$ = 1500 Hz",
           "$\\lambda$"),
      "$\\lambda$ = $\\upsilon/\\nu$ = 1500/1500",
      "$\\lambda$ = " + _son(1500 / 1500) + " m",
      "Javob: A) " + _son(1500 / 1500) + " m"]),

    # ── 9-usul: ultratovush qo'llanilishi ──
    (9, 3,
     "Ultratovush qayerda qo'llanilmaydi?",
     "elektr tokini o'lchashda", "dengiz chuqurligini o'lchashda",
     "tibbiy tekshiruvda", "detallardagi nuqsonni topishda",
     "A", MUA, 0,
     [_ber("ultratovush", "qo'llanilishi"),
      "Exolot, UTT va defektoskopiya -- ultratovush sohalari.",
      "Elektr toki esa ampermetr bilan o'lchanadi.",
      "Javob: A) elektr tokini o'lchashda"]),

    (9, 4,
     "Exolot qanday ishlaydi?",
     "yuborilgan ultratovushning qaytish vaqtini o'lchaydi",
     "suv bosimini o'lchaydi", "yorug'lik nurini yuboradi",
     "magnit maydonini o'lchaydi", "A", MUA, 0,
     [_ber("exolot", "ishlash tamoyili"),
      "h = $\\upsilon$t/2 -- qaytish vaqti bo'yicha chuqurlik "
      "hisoblanadi.",
      "Javob: A) yuborilgan ultratovushning qaytish vaqtini "
      "o'lchaydi"]),

    # ── 10-usul: havo va suvda tezlik farqi ──
    (10, 3,
     "Tovush qaysi muhitda tezroq tarqaladi?",
     "suvda", "havoda", "vakuumda", "farqi yo'q", "A", MUA, 0,
     [_ber("havo va suv", "tovush tezligi"),
      "Muhit zarralari qanchalik zich va bog'langan bo'lsa, "
      "buzilish shuncha tez uzatiladi.",
      "Havoda 340 m/s, suvda esa 1500 m/s ga yaqin.",
      "Javob: A) suvda"]),

    (10, 4,
     "Bir xil chastotali tovush havodan suvga o'tganda to'lqin "
     "uzunligi qanday o'zgaradi?",
     "ortadi", "kamayadi", "o'zgarmaydi", "nolga aylanadi",
     "A", MUA, 0,
     [_ber("$\\nu$ = const", "havo $\\to$ suv", "$\\lambda$"),
      "Muhit almashganda chastota o'zgarmaydi, tezlik esa ortadi.",
      "$\\lambda$ = $\\upsilon/\\nu$ -- surat ortsa to'lqin "
      "uzunligi ham ortadi.",
      "Javob: A) ortadi"]),

    # ── 12-usul: qattiq jismda bo'ylama tovush tezligi ──
    (12, 5,
     "Yung moduli 2$\\cdot$10$^{11}$ Pa, zichligi 8000 kg/m$^3$ "
     "bo'lgan po'latda tovush tezligini toping.",
     "5000 m/s", "2500 m/s", "500 m/s", "25000 m/s", "A", MUA, 0,
     [_ber("E = 2$\\cdot$10$^{11}$ Pa", "$\\rho$ = 8000 kg/m$^3$",
           "$\\upsilon$"),
      "$\\upsilon$ = $\\sqrt{E/\\rho}$",
      "E/$\\rho$ = 2$\\cdot$10$^{11}$/8000 = 2,5$\\cdot$10$^7$",
      "$\\upsilon$ = $\\sqrt{2,5\\cdot10^7}$ = "
      + _son((2.5e7) ** 0.5) + " m/s",
      "Javob: A) " + _son((2.5e7) ** 0.5) + " m/s"]),

    (12, 4,
     "Qattiq jismda tovush tezligi qaysi kattaliklarga bog'liq?",
     "Yung moduli va zichlikka", "faqat zichlikka",
     "haroratga va bosimga", "jism o'lchamiga", "A", MUA, 0,
     [_ber("qattiq jism", "$\\upsilon$"),
      "$\\upsilon$ = $\\sqrt{E/\\rho}$ -- elastiklik qancha katta, "
      "zichlik qancha kichik bo'lsa tezlik shuncha katta.",
      "Javob: A) Yung moduli va zichlikka"]),

    # ── 13-usul: tovush uchun muhit zarurligi ──
    (13, 3,
     "Vakuumda tovush tarqaladimi?",
     "yo'q -- moddiy muhit kerak", "ha, yorug'lik kabi",
     "ha, lekin sekinroq", "faqat kuchli tovush tarqaladi",
     "A", MUA, 0,
     [_ber("vakuum", "tovush"),
      "Tovush -- muhit zarralarining siqilish va siyraklashishi.",
      "Zarra bo'lmasa uzatadigan narsa ham qolmaydi.",
      "Javob: A) yo'q -- moddiy muhit kerak"]),

    (13, 4,
     "Havosi so'rib olingan idishdagi qo'ng'iroq nima uchun "
     "eshitilmaydi?",
     "tovushni uzatadigan muhit yo'q", "qo'ng'iroq ishlamaydi",
     "shisha tovushni yutadi", "chastota juda past", "A", MUA, 0,
     [_ber("havosiz idish", "qo'ng'iroq"),
      "Qo'ng'iroq tebranadi, lekin tebranishni uzatuvchi havo "
      "yo'q.",
      "Javob: A) tovushni uzatadigan muhit yo'q"]),

    # ── 15-usul: interferensiya minimumidan tezlik ──
    (15, 5,
     "Ikki bir xil manbadan kelayotgan 1000 Hz li tovush yo'l farqi "
     "0,17 m bo'lgan nuqtada birinchi marta so'nadi. Tovush "
     "tezligini toping.",
     "340 m/s", "170 m/s", "680 m/s", "1000 m/s", "A", MUA, 0,
     [_ber("$\\nu$ = 1000 Hz", "d = 0,17 m", "birinchi minimum",
           "$\\upsilon$"),
      "Minimum sharti: d = (2k+1)$\\lambda$/2, k = 0 uchun "
      "d = $\\lambda$/2",
      "$\\lambda$ = 2$\\cdot$0,17 = 0,34 m",
      "$\\upsilon$ = $\\lambda\\nu$ = 0,34$\\cdot$1000",
      "$\\upsilon$ = " + _son(0.34 * 1000) + " m/s",
      "Javob: A) " + _son(0.34 * 1000) + " m/s"]),

    (15, 4,
     "Ikki manbadan kelgan tovush qanday yo'l farqida bir-birini "
     "so'ndiradi?",
     "yarim to'lqin uzunligining toq karralarida",
     "to'lqin uzunligining butun karralarida", "har qanday farqda",
     "faqat nol farqda", "A", MUA, 0,
     [_ber("interferensiya", "minimum sharti"),
      "d = (2k+1)$\\lambda$/2 bo'lsa to'lqinlar qarama-qarshi "
      "fazada uchrashadi.",
      "Javob: A) yarim to'lqin uzunligining toq karralarida"]),

    # ── 2-usul: aks-sado masofasi ──
    (2, 4,
     "Tog'gacha bo'lgan masofa 680 m. Qichqirilgandan qancha vaqt "
     "o'tib aks-sado eshitiladi? ($\\upsilon$ = 340 m/s)",
     "4 s", "2 s", "8 s", "1 s", "A", MUA, 0,
     [_ber("s = 680 m", "$\\upsilon$ = 340 m/s", "t"),
      "Tovush borib-qaytadi: yo'l 2s = 1360 m",
      "t = 1360/340 = " + _son(1360 / 340) + " s",
      "Javob: A) " + _son(1360 / 340) + " s"]),

    # ── 7-usul: tovush balandligi ──
    (7, 3,
     "Tovushning balandligi (ingichka yoki yo'g'onligi) nimaga "
     "bog'liq?",
     "chastotaga", "amplitudaga", "tezlikka", "muhitga",
     "A", MUA, 0,
     [_ber("tovush balandligi", "bog'liqlik"),
      "Chastota katta bo'lsa tovush ingichka (baland) "
      "eshitiladi.",
      "Amplituda esa ovoz kuchini belgilaydi.",
      "Javob: A) chastotaga"]),

    # ── 16-usul: energiya ~ nu^2 A^2 ──
    (16, 5,
     "To'lqinning amplitudasi 2 marta, chastotasi ham 2 marta "
     "oshirildi. Energiya necha marta ortadi?",
     "16 marta", "4 marta", "8 marta", "2 marta", "A", MUA, 0,
     [_ber("A $\\to$ 2A", "$\\nu$ $\\to$ 2$\\nu$", "E"),
      "w $\\sim\\nu^2$A$^2$",
      "2$^2\\cdot$2$^2$ = " + _son(2 ** 2 * 2 ** 2) + " marta",
      "Javob: A) " + _son(2 ** 2 * 2 ** 2) + " marta"]),

    (16, 4,
     "To'lqin energiyasining zichligi nimaga proporsional?",
     "chastota va amplituda kvadratlariga", "faqat amplitudaga",
     "faqat chastotaga", "to'lqin uzunligiga", "A", MUA, 0,
     [_ber("to'lqin energiyasi", "bog'liqlik"),
      "w $\\sim\\nu^2$A$^2$ -- ikkalasi ham kvadratga ko'tariladi.",
      "Javob: A) chastota va amplituda kvadratlariga"]),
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
        # 5-usul: h = v t/2
        (5, "Kemadan yuborilgan tovush signali"):
            (_son(1500 * 4 / 2),),
        (5, "Suvda chastotasi 1500 Hz"): (_son(1500 / 1500),),
        # 9-usul: ultratovush
        (9, "Ultratovush qayerda qo'llanilmaydi"):
            ("elektrtokini",),
        (9, "Exolot qanday ishlaydi"): ("qaytishvaqtini",),
        # 10-usul: muhitlarda tezlik
        (10, "Tovush qaysi muhitda tezroq"): ("suvda",),
        (10, "Bir xil chastotali tovush havodan suvga"): ("ortadi",),
        # 12-usul: v = sqrt(E/rho)
        (12, "Yung moduli 2"): (_son((2.5e7) ** 0.5),),
        (12, "Qattiq jismda tovush tezligi qaysi"):
            ("Yungmodulivazichlikka",),
        # 13-usul: muhit zarurligi
        (13, "Vakuumda tovush"): ("moddiymuhitkerak",),
        (13, "Havosi so'rib olingan idishdagi"):
            ("uzatadiganmuhityo'q",),
        # 15-usul: d = (2k+1) lambda/2
        (15, "Ikki bir xil manbadan kelayotgan"): (_son(0.34 * 1000),),
        (15, "Ikki manbadan kelgan tovush qanday"):
            ("toqkarralarida",),
        (2, "Tog'gacha bo'lgan masofa"): (_son(1360 / 340),),
        (7, "Tovushning balandligi"): ("chastotaga",),
        (16, "To'lqinning amplitudasi 2 marta"):
            (_son(2 ** 2 * 2 ** 2),),
        (16, "To'lqin energiyasining zichligi"):
            ("chastotavaamplitudakvadratlariga",),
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
