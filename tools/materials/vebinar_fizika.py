# -*- coding: utf-8 -*-
"""Fizika vebinari — 16 misol va qadamli yechimlar.

Savollar bazada (`fizika-vebinar-bazaga-qosh.py` bilan kiritilgan),
bu yerda faqat yechim qadamlari va notiq izohlari turadi.
Interfeys `vebinar_matematika.olcha()` bilan bir xil.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika import ILDIZ, matn, orinla     # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

# (mavzu, savol_id, daraja, qadamlar)
MISOLLAR = [
 ("Kinematika", 40334, "oson", [
  "Yo'l — bosib o'tilgan masofalar yig'indisi, yo'nalishga qaramaydi.",
  "$S=80+30=110$ m",
  "Ko'chish — boshlang'ich va oxirgi nuqtani tutashtiruvchi vektor.",
  "Jism $80$ m oldinga bordi, keyin $30$ m qaytdi — boshlanishdan "
  "$50$ m uzoqda qoldi.",
  "$|\\Delta r|=80-30=50$ m",
  "Nazorat: ko'chish hech qachon yo'ldan katta bo'lmaydi ✓"]),

 ("Kinematika", 40335, "qiyin", [
  "<b>Tuzoq:</b> $(10+15):2=12{,}5$ — bu <b>noto'g'ri</b>. O'rtacha "
  "tezlik tezliklarning o'rtasi emas.",
  "Ta'rif: $v_{\\text{o'rt}}=\\dfrac{\\text{butun yo'l}}"
  "{\\text{butun vaqt}}$",
  "Yarim yo'lni $s$ deb olamiz. Birinchi yarmi: "
  "$t_1=\\dfrac{s}{10}$; ikkinchisi: $t_2=\\dfrac{s}{15}$",
  "$t=\\dfrac{s}{10}+\\dfrac{s}{15}=\\dfrac{3s+2s}{30}=\\dfrac{s}{6}$",
  "$v=\\dfrac{2s}{s/6}=12$ m/s",
  "Tayyor formula: $v=\\dfrac{2v_1v_2}{v_1+v_2}"
  "=\\dfrac{2\\cdot10\\cdot15}{25}=12$ m/s",
  "Qoida: teng <b>yo'llarda</b> o'rtacha tezlik arifmetik o'rtadan "
  "doim kichik."]),

 ("Dinamika", 40336, "oson", [
  "Nyutonning ikkinchi qonuni: $F=ma$",
  "Bizdan tezlanish so'ralgan: $a=\\dfrac{F}{m}$",
  "$a=\\dfrac{20}{5}=4$ m/s$^{2}$",
  "Birlik nazorati: $\\dfrac{\\text{N}}{\\text{kg}}"
  "=\\dfrac{\\text{kg}\\cdot\\text{m/s}^{2}}{\\text{kg}}"
  "=\\text{m/s}^{2}$ ✓"]),

 ("Dinamika", 40337, "qiyin", [
  "Nyutonning uchinchi qonuni: odam qayiqqa qanday kuch bilan ta'sir "
  "qilsa, qayiq ham odamga shunday kuch bilan ta'sir qiladi.",
  "$F_1=F_2$, ya'ni $m_1a_1=m_2a_2$",
  "$a_2=\\dfrac{m_1a_1}{m_2}$",
  "$a_2=\\dfrac{60\\cdot2}{140}=\\dfrac{120}{140}\\approx0{,}86$ "
  "m/s$^{2}$",
  "Nazorat: qayiq og'irroq, demak tezlanishi kichikroq bo'lishi kerak "
  "edi ✓"]),

 ("Saqlanish qonunlari", 40338, "oson", [
  "To'qnashuvda <b>impuls saqlanadi</b>: $m_1v_1=(m_1+m_2)v$",
  "Ikkinchi jism tinch turgani uchun uning impulsi nolga teng.",
  "$3\\cdot8=(3+5)\\cdot v$",
  "$24=8v$",
  "$v=3$ m/s",
  "Nazorat: birga harakatlangan jismlarning tezligi boshlang'ichdan "
  "kichik bo'lishi shart ✓"]),

 ("Saqlanish qonunlari", 40339, "qiyin", [
  "Ish ikki qismdan iborat: og'irlik kuchiga qarshi va ishqalanishga "
  "qarshi.",
  "Ko'tarilgan balandlik: $h=L\\sin37^\\circ=5\\cdot0{,}6=3$ m",
  "Og'irlikka qarshi ish: $A_1=mgh=2\\cdot10\\cdot3=60$ J",
  "Normal reaksiya: $N=mg\\cos37^\\circ=2\\cdot10\\cdot0{,}8=16$ N",
  "Ishqalanish kuchi: $F_{\\text{ishq}}=\\mu N=0{,}1\\cdot16=1{,}6$ N",
  "Ishqalanishga qarshi ish: $A_2=F_{\\text{ishq}}\\cdot L"
  "=1{,}6\\cdot5=8$ J",
  "To'liq ish: $A=60+8=68$ J"]),

 ("Ideal gaz qonunlari", 40340, "oson", [
  "Hajm o'zgarmagani uchun <b>Sharl qonuni</b> ishlaydi: "
  "$\\dfrac{p_1}{T_1}=\\dfrac{p_2}{T_2}$",
  "$p_2=p_1\\cdot\\dfrac{T_2}{T_1}$",
  "$p_2=10^{5}\\cdot\\dfrac{450}{300}$",
  "$p_2=1{,}5\\cdot10^{5}$ Pa",
  "Nazorat: temperatura ortdi — bosim ham ortishi kerak edi ✓"]),

 ("Ideal gaz qonunlari", 40341, "qiyin", [
  "Bosim ham, temperatura ham o'zgargan — <b>birlashgan gaz qonuni</b>: "
  "$\\dfrac{p_1V_1}{T_1}=\\dfrac{p_2V_2}{T_2}$",
  "Bizdan nisbat so'ralgan, shuning uchun $V_2/V_1$ ni ajratamiz:",
  "$\\dfrac{V_2}{V_1}=\\dfrac{p_1T_2}{p_2T_1}$",
  "$=\\dfrac{3\\cdot10^{5}\\cdot300}{10^{5}\\cdot280}"
  "=\\dfrac{900}{280}$",
  "$\\approx3{,}2$ marta",
  "Nazorat: faqat bosim hisobga olinsa $3$ marta chiqardi; "
  "temperatura ham ortgani uchun natija $3$ dan sal katta ✓"]),

 ("Termodinamika", 40342, "oson", [
  "FIK — foydali ishning olingan issiqlikka nisbati: "
  "$\\eta=\\dfrac{A}{Q_1}$",
  "$\\eta=\\dfrac{300}{1200}=0{,}25$",
  "Foizga aylantiramiz: $0{,}25\\cdot100\\%=25\\%$",
  "Nazorat: FIK hech qachon $100\\%$ ga yetmaydi ✓"]),

 ("Termodinamika", 40343, "qiyin", [
  "Bir atomli gaz uchun: $C_V=\\dfrac{3}{2}R$, $C_p=\\dfrac{5}{2}R$",
  "Termodinamikaning birinchi qonuni: $Q=\\Delta U+A$",
  "Izobarik jarayonda issiqlik shu ikkiga <b>doimiy nisbatda</b> "
  "bo'linadi: $\\dfrac{\\Delta U}{Q}=\\dfrac{C_V}{C_p}"
  "=\\dfrac{3/2}{5/2}=\\dfrac{3}{5}$",
  "$\\Delta U=\\dfrac{3}{5}\\cdot500=300$ J",
  "$A=Q-\\Delta U=500-300=200$ J",
  "Ya'ni issiqlikning $60\\%$ ichki energiyaga, $40\\%$ ishga ketadi — "
  "bu nisbat bir atomli gaz uchun doim bir xil."]),

 ("Elektrostatika", 40344, "oson", [
  "Sig'im ta'rifi: $C=\\dfrac{q}{U}$",
  "$C=\\dfrac{8\\cdot10^{-4}}{200}$",
  "$C=4\\cdot10^{-6}$ F",
  "Mikrofaradga o'tkazamiz: $1$ $\\mu$F $=10^{-6}$ F, demak "
  "$C=4$ $\\mu$F"]),

 ("Elektrostatika", 40345, "qiyin", [
  "Maydonning zaryad ustida bajargan ishi to'liq kinetik energiyaga "
  "aylanadi: $eU=\\dfrac{mv^{2}}{2}$",
  "Tezlikni ajratamiz: $v=\\sqrt{\\dfrac{2eU}{m}}$",
  "Suratni hisoblaymiz: $2\\cdot1{,}6\\cdot10^{-19}\\cdot200"
  "=6{,}4\\cdot10^{-17}$",
  "Massaga bo'lamiz: $\\dfrac{6{,}4\\cdot10^{-17}}"
  "{9{,}1\\cdot10^{-31}}\\approx7{,}0\\cdot10^{13}$",
  "$v=\\sqrt{7{,}0\\cdot10^{13}}\\approx8{,}4\\cdot10^{6}$ m/s",
  "Birlik nazorati: $\\sqrt{\\text{J/kg}}"
  "=\\sqrt{\\text{m}^{2}/\\text{s}^{2}}=\\text{m/s}$ ✓"]),

 ("O'zgarmas tok", 40346, "oson", [
  "To'liq zanjir uchun Om qonuni: $I=\\dfrac{\\varepsilon}{R+r}$",
  "<b>Ichki qarshilikni unutmang</b> — u ham zanjirning bir qismi.",
  "$I=\\dfrac{12}{5+1}=\\dfrac{12}{6}$",
  "$I=2$ A",
  "Agar $r$ hisobga olinmasa $12:5=2{,}4$ A chiqardi — bu eng ko'p "
  "uchraydigan xato."]),

 ("O'zgarmas tok", 40347, "qiyin", [
  "Manba bitta — demak har ikki holatda ham EYK bir xil.",
  "$\\varepsilon=I_1(R_1+r)$ &nbsp;va&nbsp; "
  "$\\varepsilon=I_2(R_2+r)$",
  "Tenglashtiramiz: $1{,}2(4+r)=0{,}6(9+r)$",
  "$4{,}8+1{,}2r=5{,}4+0{,}6r$",
  "$0{,}6r=0{,}6\\ \\Rightarrow\\ r=1$ $\\Omega$",
  "$\\varepsilon=1{,}2\\cdot(4+1)=6$ V",
  "Tekshirish: $0{,}6\\cdot(9+1)=6$ V ✓ — ikkala rejim ham bir xil "
  "EYK berdi."]),

 ("Geometrik optika", 40348, "oson", [
  "Yassi ko'zguda tasvir ko'zgu <b>orqasida</b>, buyum bilan bir xil "
  "masofada hosil bo'ladi.",
  "Buyum $40$ sm oldida — tasvir $40$ sm orqada.",
  "$L=40+40=80$ sm",
  "Nazorat: yassi ko'zguda tasvir doim buyumga teng va $2d$ masofada ✓"]),

 ("Geometrik optika", 40349, "qiyin", [
  "Buyum va ekran orasidagi masofa o'zgarmas: $d+f=L=90$, demak "
  "$f=90-d$",
  "Linza formulasi: $\\dfrac{1}{F}=\\dfrac{1}{d}+\\dfrac{1}{f}$",
  "$\\dfrac{1}{20}=\\dfrac{1}{d}+\\dfrac{1}{90-d}$",
  "O'ng tomonni umumiy maxrajga keltiramiz: "
  "$\\dfrac{1}{20}=\\dfrac{90}{d(90-d)}$",
  "$d(90-d)=1800\\ \\Rightarrow\\ d^{2}-90d+1800=0$",
  "$D=8100-7200=900$, &nbsp;$\\sqrt{D}=30$",
  "$d=\\dfrac{90\\pm30}{2}$, ya'ni $d=60$ sm yoki $d=30$ sm",
  "<b>Ikkala javob ham to'g'ri</b> — linzaning ikki o'rni bor "
  "(buyum va ekranni almashtirsak, yo'l teskari bo'ladi)."]),
]

IZOH = {
 40334: "Isinish savoli. Yo'l va ko'chish farqini doskada strelka bilan "
        "ko'rsating. Chatga javob yozdiring.",
 40335: "<em>«Kim 12,5 deb yozdi?»</em> — chatda ko'pchilik shunday "
        "yozadi. Aynan shu xato ustiga dars quring: o'rtacha tezlik "
        "tezliklarning o'rtasi EMAS.",
 40336: "Eng oddiy formula, lekin birlik nazoratini ko'rsating — bu "
        "keyingi qiyin misollarda asqotadi.",
 40337: "Nyuton III ni kundalik misol bilan bog'lang: qayiqdan "
        "sakraganda qayiq orqaga suriladi. Massalar nisbatiga urg'u "
        "bering.",
 40338: "Impuls saqlanish qonunining eng sof ko'rinishi. "
        "<em>«Nima uchun tezlik kamaydi?»</em> deb so'rang.",
 40339: "Eng ko'p qadamli misol. Shoshilmang: avval balandlik, keyin "
        "ikkita ish alohida, oxirida qo'shish. Har qadamni doskada "
        "yozing.",
 40340: "Qaysi kattalik o'zgarmagan — shuni birinchi aniqlash kerak. "
        "<em>«Hajm o'zgarmasa, qaysi qonun?»</em> deb chatdan so'rang.",
 40341: "Ikkita kattalik bir vaqtda o'zgarganda birlashgan qonun "
        "ishlatiladi. Nisbatni ajratib olishni alohida ko'rsating.",
 40342: "Tez o'ting. FIK — nisbat, boshqa hech narsa emas.",
 40343: "Eng qimmat termodinamika usuli: izobarikda issiqlik doimiy "
        "nisbatda bo'linadi. Buni bilgan o'quvchi bunday savolni "
        "20 soniyada yechadi.",
 40344: "Sig'im ta'rifi va mikrofaradga o'tkazish. Ko'rsatkichli "
        "sonlar bilan ishlashni takrorlang.",
 40345: "Energiya yondashuvi — kinematikaga kirmasdan. Birlik "
        "nazoratini oxirida albatta ko'rsating.",
 40346: "Ichki qarshilik — eng ko'p unutiladigan narsa. "
        "<em>«Kim 2,4 deb yozdi?»</em> deb so'rang.",
 40347: "Ikki noma'lumli sistema. Kalit fikr: manba bitta, demak EYK "
        "ikkala holatda bir xil. Tekshirishni albatta qiling.",
 40348: "Oddiy, lekin ko'pchilik 40 deb javob beradi — savolda "
        "«buyum bilan tasvir orasi» deyilgan.",
 40349: "Yakuniy misol. Ikkita javob chiqishi o'quvchini "
        "hayron qoldiradi — nega ikkitasini alohida tushuntiring.",
}


def olcha() -> list[dict]:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    natija = []
    for mavzu, qid, daraja, qadamlar in MISOLLAR:
        r = db.execute("select * from question_bank_v2 where id=?",
                       (qid,)).fetchone()
        if not r:
            raise SystemExit("savol topilmadi: %d" % qid)
        mt = db.execute("select name, frequency from method_types where id=?",
                        (r["method_type_id"],)).fetchone()
        chast, orin, orinlar = "", "", []
        if mt and mt["frequency"]:
            b = mt["frequency"].split("·")
            chast = b[0].strip()
            orin = b[-1].strip() if len(b) > 1 else ""
            orinlar = orinla(orin)
        opt = json.loads(r["options_json"])
        tana = re.split(r"\\begin\{tabular\}", r["latex_body"])[0]
        tana = re.sub(r"\\medskip\s*$", "", tana).strip()
        vaqt = "%02d:00" % (4 + round(len(natija) * 4.5))
        natija.append(dict(
            tid=r["topic_id"], mavzu=mavzu, qid=qid, daraja=daraja, vaqt=vaqt,
            sav=matn(tana), var=[matn(opt[k]) for k in "ABCD"],
            togri="ABCD".index(r["answer_key"]),
            qadamlar=[matn(q) for q in qadamlar],
            javob=matn(opt[r["answer_key"]]),
            izoh=IZOH.get(qid, ""), usul=mt["name"] if mt else "",
            chastota=chast, orin=orin, orinlar=orinlar,
            sav_tex=tana, var_tex=[opt[k] for k in "ABCD"],
            qadam_tex=list(qadamlar), javob_tex=opt[r["answer_key"]],
        ))
    db.close()
    return natija


if __name__ == "__main__":
    for m in olcha():
        print("%-22s %-6s %-24s %s" % (m["mavzu"][:22], m["daraja"],
                                       m["chastota"] + " " + m["orin"],
                                       re.sub("<[^>]+>", "", m["javob"])[:30]))
