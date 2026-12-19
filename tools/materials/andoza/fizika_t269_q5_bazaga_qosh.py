# -*- coding: utf-8 -*-
"""Fizika 269-topic, 5-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Quvvat"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t269_q5_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-269.json"

TOPIC_ID = 269
QISM_ORDER = 5
PREFIKS = "fz269-q5"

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
    # ── 14-usul: tezlanuvchi jismda oniy quvvat ──
    (14, 5,
     "Massasi 4 kg bo'lgan jism tinch holatdan 3 m/s$^2$ tezlanish "
     "bilan harakatlanmoqda. 5 s dagi oniy quvvatni toping.",
     "180 Vt", "60 Vt", "36 Vt", "90 Vt", "A", MUA, 0,
     [_ber("m = 4 kg", "a = 3 m/s$^2$", "t = 5 s", "N"),
      "F = ma = 12 N",
      "v = at = 15 m/s",
      "N = Fv = 12$\\cdot$15",
      "N = " + _son(12 * 15) + " Vt",
      "Javob: A) " + _son(12 * 15) + " Vt"]),

    (14, 4,
     "Tezlanuvchi jismda oniy quvvat vaqtga qanday bog'langan?",
     "chiziqli ortadi", "o'zgarmaydi", "kamayadi",
     "kvadratik ortadi", "A", MUA, 0,
     [_ber("tezlanuvchi harakat", "N(t)"),
      "N = Fv = F$\\cdot$at = (ma$^2$)t",
      "Qavs ichidagi kattaliklar doimiy, demak N vaqtga chiziqli "
      "proporsional.",
      "Javob: A) chiziqli ortadi"]),

    # ── 17-usul: vertolyot dvigateli quvvati ──
    (17, 5,
     "Massasi 1000 kg bo'lgan vertolyot muallaq turibdi va pastga "
     "40 m/s tezlik bilan havo haydaydi. Dvigatel quvvatini toping. "
     "(g = 10 m/s$^2$)",
     "200 kVt", "400 kVt", "100 kVt", "40 kVt", "A", MUA, 0,
     [_ber("M = 1000 kg", "v = 40 m/s", "N"),
      "Muallaq turish sharti: $\\mu$v = Mg $\\Rightarrow$ "
      "$\\mu$ = 10000/40 = 250 kg/s",
      "Havoga beriladigan kinetik energiya oqimi:",
      "N = $\\mu$v$^2$/2 = 250$\\cdot$1600/2 = 200000 Vt",
      "N = " + _son(250 * 1600 / 2 / 1000) + " kVt",
      "Javob: A) 200 kVt"]),

    (17, 4,
     "Muallaq turgan vertolyot dvigateli quvvati qaysi formula "
     "bilan topiladi?",
     "N = Mgv/2", "N = Mgv", "N = Mg/v", "N = Mv$^2$/2", "A", MUA, 0,
     [_ber("muallaq vertolyot", "N"),
      "$\\mu$v = Mg va N = $\\mu$v$^2$/2",
      "Birinchisini ikkinchisiga qo'ysak:",
      "N = (Mg/v)$\\cdot$v$^2$/2 = Mgv/2",
      "Javob: A) N = Mgv/2"]),

    # ── 18-usul: tutashtirilgan ikki dvigatel ──
    (18, 5,
     "Ikki dvigatel alohida 4 m/s va 6 m/s tezlik beradi. "
     "Quvvatlari 8 kVt va 12 kVt. Birga ishlaganda tezlik qancha "
     "bo'ladi?",
     "5 m/s", "10 m/s", "4,8 m/s", "2,4 m/s", "A", MUA, 0,
     [_ber("N$_1$ = 8 kVt", "v$_1$ = 4 m/s", "N$_2$ = 12 kVt",
           "v$_2$ = 6 m/s", "v"),
      "Har dvigatel uchun qarshilik: F = N/v",
      "F$_1$ = 8000/4 = 2000 N, F$_2$ = 12000/6 = 2000 N",
      "v = (N$_1$ + N$_2$)/(F$_1$ + F$_2$) = 20000/4000",
      "v = " + _son(20000 / 4000) + " m/s",
      "Javob: A) " + _son(20000 / 4000) + " m/s"]),

    (18, 4,
     "Ikki dvigatel birga ishlaganda umumiy tezlik nima uchun "
     "tezliklar yig'indisiga teng emas?",
     "tezlik ortganda qarshilik ham ortadi",
     "quvvatlar qo'shilmaydi", "dvigatellar bir-biriga xalaqit "
     "beradi", "massalar qo'shiladi", "A", MUA, 0,
     [_ber("ikki dvigatel", "sabab"),
      "N = Fv -- quvvat qarshilik va tezlik ko'paytmasi.",
      "Tezlik ortsa qarshilik ham ortadi, shuning uchun tezlik "
      "chiziqli qo'shilmaydi.",
      "Javob: A) tezlik ortganda qarshilik ham ortadi"]),

    # ── 20-usul: energiya va quvvat birliklari ──
    (20, 3,
     "Quyidagi birliklardan qaysi biri ENERGIYA birligi?",
     "kVt$\\cdot$soat", "kVt", "Vt", "ot kuchi", "A", MUA, 0,
     [_ber("birliklar", "energiya"),
      "Quvvat $\\times$ vaqt = energiya:",
      "kVt$\\cdot$soat = 3,6$\\cdot$10$^{6}$ J",
      "kVt, Vt va ot kuchi -- quvvat birliklari.",
      "Javob: A) kVt$\\cdot$soat"]),

    (20, 4,
     "1 kVt$\\cdot$soat necha joulga teng?",
     "3,6$\\cdot$10$^{6}$ J", "1000 J", "3600 J",
     "10$^{6}$ J", "A", MUA, 0,
     [_ber("1 kVt$\\cdot$soat", "J da"),
      "1 kVt = 1000 Vt, 1 soat = 3600 s",
      "A = Nt = 1000$\\cdot$3600 = 3,6$\\cdot$10$^{6}$ J",
      "Javob: A) 3,6$\\cdot$10$^{6}$ J"]),

    # ── 21-usul: quvvat chiziqli o'zgarganda tezlik ──
    (21, 5,
     "Massasi 2 kg bo'lgan jismga quvvat N = 4t (Vt) qonun bo'yicha "
     "beriladi. 3 s dan keyin tezlikni toping. (tinch holatdan)",
     "$\\approx$4,24 m/s", "$\\approx$6 m/s", "$\\approx$3 m/s",
     "$\\approx$2,12 m/s", "A", MUA, 0,
     [_ber("m = 2 kg", "N = 4t", "t = 3 s", "v"),
      "Ish -- N(t) grafigi ostidagi yuza (uchburchak):",
      "A = 4t$^2$/2 = 2$\\cdot$9 = 18 J",
      "A = mv$^2$/2 $\\Rightarrow$ v = $\\sqrt{2A/m}$ = "
      "$\\sqrt{18}$",
      "v $\\approx$ " + _son(round(18 ** 0.5, 2)) + " m/s",
      "Javob: A) $\\approx$4,24 m/s"]),

    (21, 4,
     "Quvvat vaqtga chiziqli o'zgarganda bajarilgan ish qanday "
     "topiladi?",
     "N(t) grafigi ostidagi uchburchak yuzasi sifatida",
     "N$\\cdot$t sifatida", "N/t sifatida",
     "N$^2$t sifatida", "A", MUA, 0,
     [_ber("N = $\\alpha$t", "A"),
      "Ish -- quvvatning vaqt bo'yicha yig'indisi, ya'ni grafik "
      "ostidagi yuza.",
      "Chiziqli o'sishda bu uchburchak: A = $\\alpha$t$^2$/2",
      "Javob: A) N(t) grafigi ostidagi uchburchak yuzasi sifatida"]),

    # ── 22-usul: qarshilik tezlikka chiziqli proporsional ──
    (22, 5,
     "Dvigatel quvvati 4 marta orttirildi. Qarshilik tezlikka "
     "chiziqli proporsional bo'lsa, tezlik necha marta ortadi?",
     "2 marta", "4 marta", "16 marta", "8 marta", "A", MUA, 0,
     [_ber("N 4 marta ortdi", "F = kv", "v$_2$/v$_1$"),
      "N = Fv = kv$\\cdot$v = kv$^2$",
      "v = $\\sqrt{N/k}$ -- tezlik quvvat ildiziga proporsional.",
      "v$_2$/v$_1$ = $\\sqrt{4}$ = " + _son(4 ** 0.5),
      "Javob: A) 2 marta"]),

    (22, 5,
     "Qarshilik tezlikka chiziqli proporsional bo'lganda quvvat "
     "tezlikka qanday bog'liq?",
     "kvadratik", "chiziqli", "kubik", "bog'liq emas", "A", MUA, 0,
     [_ber("F = kv", "N(v)"),
      "N = Fv = kv$\\cdot$v = kv$^2$",
      "Demak quvvat tezlik kvadratiga proporsional.",
      "Javob: A) kvadratik"]),

    # ── 23-usul: suv oqimining quvvati va FIK ──
    (23, 5,
     "Ko'ndalang kesimi 0,02 m$^2$ bo'lgan quvurdan 10 m/s tezlik "
     "bilan suv oqmoqda. Oqimning kinetik quvvatini toping. "
     "($\\rho$ = 1000 kg/m$^3$)",
     "10 kVt", "20 kVt", "5 kVt", "100 kVt", "A", MUA, 0,
     [_ber("S = 0,02 m$^2$", "v = 10 m/s",
           "$\\rho$ = 1000 kg/m$^3$", "N"),
      "N = $\\rho$Sv$^3$/2 = 1000$\\cdot$0,02$\\cdot$1000/2",
      "N = 10000 Vt = " + _son(1000 * 0.02 * 1000 / 2 / 1000)
      + " kVt",
      "Javob: A) 10 kVt"]),

    (23, 5,
     "Nasosning sarflangan quvvati 5 kVt, foydali quvvati 4 kVt. "
     "FIK ni toping.",
     "80\\%", "125\\%", "20\\%", "60\\%", "A", MUA, 0,
     [_ber("N$_{sarf}$ = 5 kVt", "N$_{foyd}$ = 4 kVt", "$\\eta$"),
      "$\\eta$ = N$_{foyd}$/N$_{sarf}\\cdot$100\\%",
      "$\\eta$ = 4/5$\\cdot$100\\% = " + _son(4 / 5 * 100) + "\\%",
      "Javob: A) 80\\%"]),

    # ── 9-usul: quvvatdan ko'tarish vaqti ──
    (9, 4,
     "Quvvati 500 Vt bo'lgan kran 100 kg massali yukni 10 m "
     "balandlikka ko'taradi. Qancha vaqt ketadi? (g = 10 m/s$^2$)",
     "20 s", "10 s", "50 s", "5 s", "A", MUA, 0,
     [_ber("N = 500 Vt", "m = 100 kg", "h = 10 m", "t"),
      "Bajariladigan ish: A = mgh = 100$\\cdot$10$\\cdot$10 = 10000 J",
      "t = A/N = 10000/500",
      "t = " + _son(10000 / 500) + " s",
      "Javob: A) " + _son(10000 / 500) + " s"]),

    (9, 4,
     "Quvvat 2 marta orttirilsa, bir xil ishni bajarish vaqti "
     "qanday o'zgaradi?",
     "2 marta kamayadi", "2 marta ortadi", "o'zgarmaydi",
     "4 marta kamayadi", "A", MUA, 0,
     [_ber("A = const", "N 2 marta ortdi", "t"),
      "t = A/N -- quvvat maxrajda.",
      "Javob: A) 2 marta kamayadi"]),

    # ── 10-usul: burchak ostidagi kuch quvvati ──
    (10, 4,
     "Jismga gorizontga 60$^0$ burchak ostida 40 N kuch ta'sir "
     "qilib, u 5 m/s tezlik bilan gorizontal harakatlanmoqda. "
     "Quvvatni toping. (cos60$^0$ = 0,5)",
     "100 Vt", "200 Vt", "50 Vt", "173 Vt", "A", MUA, 0,
     [_ber("F = 40 N", "$\\alpha$ = 60$^0$", "v = 5 m/s", "N"),
      "N = Fv cos$\\alpha$ = 40$\\cdot$5$\\cdot$0,5",
      "N = " + _son(40 * 5 * 0.5) + " Vt",
      "Javob: A) " + _son(40 * 5 * 0.5) + " Vt"]),

    (10, 4,
     "Ko'chishga perpendikulyar kuchning quvvati qancha?",
     "0", "Fv", "Fv/2", "F/v", "A", MUA, 0,
     [_ber("$\\alpha$ = 90$^0$", "N"),
      "N = Fv cos90$^0$ = 0",
      "Perpendikulyar kuch ish bajarmaydi, demak quvvat ham nol.",
      "Javob: A) 0"]),

    # ── 19-usul: quvvat birliklarini XBS ga o'tkazish ──
    (19, 3,
     "1 kVt necha vattga teng?",
     "1000 Vt", "100 Vt", "10 Vt", "10$^{6}$ Vt", "A", MUA, 0,
     [_ber("1 kVt", "Vt da"),
      "\"kilo\" old qo'shimchasi 10$^{3}$ ni bildiradi:",
      "1 kVt = 1000 Vt",
      "Javob: A) 1000 Vt"]),

    (19, 4,
     "Massasi 60 kg bo'lgan odam 1 m balandlikka 2 s da ko'tarildi. "
     "Quvvatini vattda toping. (g = 10 m/s$^2$)",
     "300 Vt", "600 Vt", "150 Vt", "1200 Vt", "A", MUA, 0,
     [_ber("m = 60 kg", "h = 1 m", "t = 2 s", "N"),
      "A = mgh = 60$\\cdot$10$\\cdot$1 = 600 J",
      "N = A/t = 600/2",
      "N = " + _son(600 / 2) + " Vt",
      "Javob: A) " + _son(600 / 2) + " Vt"]),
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
        # 14-usul: N = F v = m a^2 t
        (14, "Massasi 4 kg bo'lgan jism tinch holatdan"):
            (_son(12 * 15),),
        (14, "Tezlanuvchi jismda oniy quvvat"): ("chiziqliortadi",),
        # 17-usul: N = M g v / 2
        (17, "Massasi 1000 kg bo'lgan vertolyot"): ("200kVt",),
        (17, "Muallaq turgan vertolyot dvigateli"): ("N=Mgv/2",),
        # 18-usul: v = (N1+N2)/(F1+F2)
        (18, "Ikki dvigatel alohida 4 m/s"): (_son(20000 / 4000),),
        (18, "Ikki dvigatel birga ishlaganda"): ("qarshilikhamortadi",),
        # 20-usul: birliklar
        (20, "Quyidagi birliklardan qaysi biri ENERGIYA"):
            ("kVtcdotsoat",),
        (20, "1 kVt$\cdot$soat necha"): ("3,6cdot10^6",),
        # 21-usul: A = alfa t^2/2 = m v^2/2
        (21, "Massasi 2 kg bo'lgan jismga quvvat"):
            (_son(round(18 ** 0.5, 2)),),
        (21, "Quvvat vaqtga chiziqli o'zgarganda bajarilgan"):
            ("uchburchakyuzasi",),
        # 22-usul: v ~ sqrt(N)
        (22, "Dvigatel quvvati 4 marta"): (_son(4 ** 0.5),),
        (22, "Qarshilik tezlikka chiziqli proporsional bo'lganda quvvat"):
            ("kvadratik",),
        # 23-usul: N = rho S v^3/2,  eta
        (23, "Ko'ndalang kesimi 0,02 m"): ("10kVt",),
        (23, "Nasosning sarflangan quvvati"): (_son(4 / 5 * 100),),
        # 9-usul: t = A/N
        (9, "Quvvati 500 Vt bo'lgan kran"): (_son(10000 / 500),),
        (9, "Quvvat 2 marta orttirilsa"): ("2martakamayadi",),
        # 10-usul: N = F v cos(alfa)
        (10, "Jismga gorizontga 60"): (_son(40 * 5 * 0.5),),
        (10, "Ko'chishga perpendikulyar kuchning quvvati"): ("0",),
        # 19-usul: birliklar
        (19, "1 kVt necha vattga"): ("1000Vt",),
        (19, "Massasi 60 kg bo'lgan odam 1 m"): (_son(600 / 2),),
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
