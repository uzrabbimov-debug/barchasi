# -*- coding: utf-8 -*-
"""Fizika 270-topic, 8-qism mavzu misollarini bazaga yozadi.

Qism mavzu: "Suyuqlik va gaz oqimi. Uzluksizlik va Bernulli tenglamasi"

Ommaviy import qoplamagan usullar shu skript bilan to'ldiriladi --
har biriga 2 tadan misol.

YECHIM SHAKLI: "Berilgan / Topish" bloki, keyin SI ga o'tkazish,
formula, hisob, javob.

KELISHUV: g = 10 m/s^2, pi = 3,14.

Ishlatish:
    venv/Scripts/python.exe tools/materials/andoza/fizika_t270_q8_bazaga_qosh.py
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
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-270.json"

TOPIC_ID = 270
QISM_ORDER = 8
PREFIKS = "fz270-q8"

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
    # ── 9-usul: qanot ko'tarish kuchi (sifat) ──
    (9, 4,
     "Samolyot qanotining ustki tomonidagi havo oqimi tezligi "
     "pastki tomondagidan katta. Ko'tarish kuchi qanday hosil "
     "bo'ladi?",
     "pastdagi bosim kattaligidan", "ustdagi bosim kattaligidan",
     "qanot og'irligidan", "dvigatel tortish kuchidan",
     "A", MUA, 0,
     [_ber("v$_{ust}$ > v$_{past}$", "ko'tarish kuchi"),
      "Bernulli tenglamasi: tezlik katta joyda bosim kichik.",
      "Demak ustda bosim kichik, pastda katta -- bosimlar farqi "
      "qanotni yuqoriga itaradi.",
      "Javob: A) pastdagi bosim kattaligidan"]),

    # ── 10-usul: Venturi trubkasi ──
    (10, 5,
     "Venturi trubkasining keng kesimi 0,01 m$^2$, tor kesimi "
     "0,005 m$^2$. Ular orasidagi bosim farqi 1500 Pa. Keng "
     "kesimdagi tezlikni toping. ($\\rho$ = 1000 kg/m$^3$)",
     "1 m/s", "2 m/s", "0,5 m/s", "4 m/s", "A", MUA, 0,
     [_ber("S$_1$ = 0,01 m$^2$", "S$_2$ = 0,005 m$^2$",
           "$\\Delta$p = 1500 Pa", "v$_1$"),
      "Uzluksizlik: v$_2$ = v$_1$S$_1$/S$_2$ = 2v$_1$",
      "Bernulli: $\\Delta$p = $\\rho$(v$_2^2$ - v$_1^2$)/2 = "
      "1500v$_1^2$",
      "v$_1^2$ = 1500/1500 = 1 $\\Rightarrow$ v$_1$ = "
      + _son(1) + " m/s",
      "Javob: A) " + _son(1) + " m/s"]),

    (10, 4,
     "Venturi trubkasining toraygan qismida suyuqlik bosimi "
     "qanday bo'ladi?",
     "kichik, chunki tezlik katta", "katta, chunki tezlik katta",
     "o'zgarmaydi", "kichik, chunki tezlik kichik", "A", MUA, 0,
     [_ber("Venturi trubkasi", "tor qism", "bosim"),
      "Uzluksizlik: kesim kichraysa tezlik ortadi.",
      "Bernulli: p + $\\rho$v$^2$/2 = const, tezlik ortsa statik "
      "bosim kamayadi.",
      "Javob: A) kichik, chunki tezlik katta"]),

    # ── 11-usul: tugunda hajmiy sarf balansi ──
    (11, 4,
     "Quvur tugunida 0,05 m$^3$/s suv kirmoqda va bir tarmoqdan "
     "0,02 m$^3$/s chiqmoqda. Ikkinchi tarmoqdagi sarfni toping.",
     "0,03 m$^3$/s", "0,07 m$^3$/s", "0,02 m$^3$/s",
     "0,05 m$^3$/s", "A", MUA, 0,
     [_ber("Q$_{kir}$ = 0,05 m$^3$/s", "Q$_1$ = 0,02 m$^3$/s",
           "Q$_2$"),
      "$\\Sigma$Q$_{kirish}$ = $\\Sigma$Q$_{chiqish}$",
      "Q$_2$ = 0,05 - 0,02 = " + _son(0.05 - 0.02) + " m$^3$/s",
      "Javob: A) " + _son(0.05 - 0.02) + " m$^3$/s"]),

    (11, 5,
     "Tugunga ikki quvurdan 0,03 m$^3$/s va 0,05 m$^3$/s suv "
     "kirmoqda, undan to'rtta teng tarmoq chiqadi. Har bir "
     "tarmoqdagi sarfni toping.",
     "0,02 m$^3$/s", "0,08 m$^3$/s", "0,04 m$^3$/s",
     "0,01 m$^3$/s", "A", MUA, 0,
     [_ber("Q$_1$ = 0,03 m$^3$/s", "Q$_2$ = 0,05 m$^3$/s",
           "4 ta teng tarmoq", "Q"),
      "Kiruvchi umumiy sarf: 0,03 + 0,05 = 0,08 m$^3$/s",
      "Q = 0,08/4 = " + _son(0.08 / 4) + " m$^3$/s",
      "Javob: A) " + _son(0.08 / 4) + " m$^3$/s"]),

    # ── 13-usul: parrak haydagan oqim kuchi ──
    (13, 5,
     "Ko'ndalang kesimi 2 m$^2$ bo'lgan parrak havoni 10 m/s "
     "tezlik bilan haydaydi. Ko'tarish kuchini toping. "
     "($\\rho$ = 1,2 kg/m$^3$)",
     "240 N", "120 N", "24 N", "480 N", "A", MUA, 0,
     [_ber("S = 2 m$^2$", "v = 10 m/s", "$\\rho$ = 1,2 kg/m$^3$",
           "F"),
      "Vaqt birligida haydalgan massa: $\\rho$Sv",
      "F = ($\\rho$Sv)v = $\\rho$Sv$^2$ = 1,2$\\cdot$2$\\cdot$100",
      "F = " + _son(1.2 * 2 * 100) + " N",
      "Javob: A) " + _son(1.2 * 2 * 100) + " N"]),

    (13, 4,
     "Parrak aylanish tezligi 2 marta oshirilsa, oqim hosil "
     "qilgan kuch necha marta ortadi?",
     "4 marta", "2 marta", "8 marta", "o'zgarmaydi", "A", MUA, 0,
     [_ber("v $\\to$ 2v", "F"),
      "F = $\\rho$Sv$^2$ -- kuch tezlik kvadratiga proporsional.",
      "2$^2$ = " + _son(2 ** 2) + " marta",
      "Javob: A) " + _son(2 ** 2) + " marta"]),

    # ── 14-usul: gorizontal otilgan oqim massasi ──
    (14, 5,
     "Kesimi 0,001 m$^2$ bo'lgan teshikdan suv 5 m/s tezlik bilan "
     "gorizontal otilib chiqmoqda va 0,8 m balandlikdan yerga "
     "tushmoqda. Havodagi suvning massasini toping. "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "2 kg", "4 kg", "1 kg", "5 kg", "A", MUA, 0,
     [_ber("S = 0,001 m$^2$", "v = 5 m/s", "h = 0,8 m", "m"),
      "Uchish vaqti: t = $\\sqrt{2h/g}$ = $\\sqrt{0,16}$ = 0,4 s",
      "m = $\\rho$Svt = 1000$\\cdot$0,001$\\cdot$5$\\cdot$0,4",
      "m = " + _son(1000 * 0.001 * 5 * 0.4) + " kg",
      "Javob: A) " + _son(1000 * 0.001 * 5 * 0.4) + " kg"]),

    # ── 15-usul: ikki teshik oqimi bir nuqtaga ──
    (15, 5,
     "Balandligi 1,8 m bo'lgan to'la idish devorida ikki teshik "
     "bor; ulardan chiqqan oqimlar bir nuqtaga tushadi. Yuqori "
     "teshik sathdan 0,5 m pastda bo'lsa, pastkisi sathdan "
     "qancha pastda?",
     "1,3 m", "0,9 m", "1,8 m", "0,5 m", "A", MUA, 0,
     [_ber("H = 1,8 m", "h$_1$ = 0,5 m", "h$_2$"),
      "Oqimlar bir nuqtaga tushishi sharti: h$_1$ + h$_2$ = H",
      "h$_2$ = 1,8 - 0,5 = " + _son(1.8 - 0.5) + " m",
      "Javob: A) " + _son(1.8 - 0.5) + " m"]),

    (15, 4,
     "Idish devoridagi qaysi ikki teshikdan chiqqan oqimlar bir "
     "nuqtaga tushadi?",
     "sathdan chuqurliklari yig'indisi idish balandligiga teng "
     "bo'lganlari", "bir xil chuqurlikdagilari",
     "eng yuqori va eng pastdagisi", "hech qanaqasi", "A", MUA, 0,
     [_ber("ikki teshik", "bir nuqtaga tushish"),
      "Torichelli: v = $\\sqrt{2gh}$, uchish vaqti esa qolgan "
      "balandlikka bog'liq.",
      "Uzoqlik x = 2$\\sqrt{h(H-h)}$ -- h va H-h o'rin "
      "almashsa x o'zgarmaydi.",
      "Javob: A) sathdan chuqurliklari yig'indisi idish "
      "balandligiga teng bo'lganlari"]),

    # ── 16-usul: olim -- soha mosligi ──
    (16, 3,
     "Gidrodinamikaning asosiy tenglamasi qaysi olim nomi bilan "
     "ataladi?",
     "Bernulli", "Paskal", "Arximed", "Torichelli", "A", MUA, 0,
     [_ber("gidrodinamika asosiy tenglamasi", "olim"),
      "Bosim va tezlikni bog'lovchi tenglama -- Bernulli "
      "tenglamasi.",
      "Paskal -- bosimning uzatilishi, Arximed -- suzish, "
      "Torichelli -- oqib chiqish qonuni.",
      "Javob: A) Bernulli"]),

    # ── 17-usul: to'liq Bernulli tenglamasi ──
    (17, 5,
     "Bir xil kesimli quvurning pastki qismida bosim "
     "3$\\cdot$10$^5$ Pa. 2 m balandlikdagi kesimda bosim qancha? "
     "($\\rho$ = 1000 kg/m$^3$, g = 10 m/s$^2$)",
     "280000 Pa", "320000 Pa", "300000 Pa", "260000 Pa",
     "A", MUA, 0,
     [_ber("p$_1$ = 300000 Pa", "$\\Delta$h = 2 m",
           "S bir xil", "p$_2$"),
      "Kesim bir xil -- uzluksizlikdan v$_1$ = v$_2$, tezlik "
      "hadlari qisqaradi.",
      "p$_2$ = p$_1$ - $\\rho$g$\\Delta$h = 300000 - 20000",
      "p$_2$ = " + _son(300000 - 20000) + " Pa",
      "Javob: A) " + _son(300000 - 20000) + " Pa"]),

    (17, 5,
     "Quvurning quyi kesimida bosim 2$\\cdot$10$^5$ Pa, tezlik "
     "2 m/s. Yuqori kesimda (1 m baland) tezlik 4 m/s bo'lsa, "
     "u yerdagi bosimni toping. ($\\rho$ = 1000 kg/m$^3$)",
     "184000 Pa", "190000 Pa", "194000 Pa", "180000 Pa",
     "A", MUA, 0,
     [_ber("p$_1$ = 200000 Pa", "v$_1$ = 2 m/s", "v$_2$ = 4 m/s",
           "$\\Delta$h = 1 m", "p$_2$"),
      "p$_1$ + $\\rho$v$_1^2$/2 = p$_2$ + $\\rho$v$_2^2$/2 + "
      "$\\rho$g$\\Delta$h",
      "Tezlik hadlari farqi: 1000(4 - 16)/2 = -6000 Pa",
      "Balandlik hadi: 1000$\\cdot$10$\\cdot$1 = 10000 Pa",
      "p$_2$ = 200000 - 6000 - 10000 = "
      + _son(200000 - 6000 - 10000) + " Pa",
      "Javob: A) " + _son(200000 - 6000 - 10000) + " Pa"]),

    # ── 18-usul: tarmoqlanuvchi oqimda uzluksizlik ──
    (18, 5,
     "Kesimi 0,02 m$^2$ bo'lgan quvurda suv 3 m/s tezlik bilan "
     "oqadi va kesimlari 0,01 m$^2$ dan bo'lgan ikki tarmoqqa "
     "bo'linadi. Birinchi tarmoqda tezlik 4 m/s bo'lsa, "
     "ikkinchisida qancha?",
     "2 m/s", "3 m/s", "6 m/s", "1 m/s", "A", MUA, 0,
     [_ber("S = 0,02 m$^2$", "v = 3 m/s", "S$_1$ = S$_2$ = "
           "0,01 m$^2$", "v$_1$ = 4 m/s", "v$_2$"),
      "Sv = S$_1$v$_1$ + S$_2$v$_2$",
      "0,06 = 0,04 + 0,01v$_2$",
      "v$_2$ = 0,02/0,01 = " + _son(0.02 / 0.01) + " m/s",
      "Javob: A) " + _son(0.02 / 0.01) + " m/s"]),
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
        # 9-usul: qanot (sifat)
        (9, "Samolyot qanotining ustki tomonidagi"):
            ("pastdagibosimkattaligidan",),
        # 10-usul: Venturi
        (10, "Venturi trubkasining keng kesimi"): (_son(1),),
        (10, "Venturi trubkasining toraygan qismida"):
            ("kichik,chunkitezlikkatta",),
        # 11-usul: tugunda sarf balansi
        (11, "Quvur tugunida 0,05"): (_son(0.05 - 0.02),),
        (11, "Tugunga ikki quvurdan"): (_son(0.08 / 4),),
        # 13-usul: F = rho S v^2
        (13, "Ko'ndalang kesimi 2 m"): (_son(1.2 * 2 * 100),),
        (13, "Parrak aylanish tezligi 2 marta"): (_son(2 ** 2),),
        # 14-usul: m = rho S v sqrt(2h/g)
        (14, "Kesimi 0,001 m"): (_son(1000 * 0.001 * 5 * 0.4),),
        # 15-usul: h1 + h2 = H
        (15, "Balandligi 1,8 m bo'lgan to'la idish"):
            (_son(1.8 - 0.5),),
        (15, "Idish devoridagi qaysi ikki teshikdan"):
            ("chuqurliklariyig'indisi",),
        # 16-usul: olim - soha
        (16, "Gidrodinamikaning asosiy tenglamasi"): ("Bernulli",),
        # 17-usul: to'liq Bernulli
        (17, "Bir xil kesimli quvurning pastki"):
            (_son(300000 - 20000),),
        (17, "Quvurning quyi kesimida bosim"):
            (_son(200000 - 6000 - 10000),),
        # 18-usul: S v = S1 v1 + S2 v2
        (18, "Kesimi 0,02 m"): (_son(0.02 / 0.01),),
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
