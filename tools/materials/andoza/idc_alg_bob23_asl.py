# -*- coding: utf-8 -*-
"""IDC "1-kitob" 23-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Tenglama va tenglamalar sistemasi orqali yechiladigan matnli
masalalar", 271--283-bet.

Mavzuda chizma yo'q; masalalar to'liq matnli.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 26.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob23_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_23-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 23, 271, 282, 100
NOM = "Tenglama va tenglamalar sistemasi orqali yechiladigan matnli masalalar"

SARLAVHA: dict[int, str] = {}
SHUBHALI: list[int] = []

# Masalalar KITOB TARTIBIDA. Ro'yxat indeksi + 1 = kitobdagi raqam.
MASALALAR: list[str] = [
    # ── 271-bet, 1--13 ────────────────────────────────────────
    "Ikkita son yig'indisi $80$ ga teng. Sonlardan biri ikkinchisidan "
    "$3$ marta katta bo'lsa, kichik sonni toping.",
    "Sonlardan biri ikkinchisidan $4$ marta katta. Bu ikkita son "
    "yig'indisi $120$ ga teng bo'lsa, katta sonni toping.",
    "Sonlardan biri ikkinchisidan $7$ marta katta. Bu ikkita son "
    "ayirmasi $24$ ga teng bo'lsa, katta sonni toping.",
    "Sonlardan biri ikkinchisidan $5$ marta katta. Bu ikkita son "
    "ayirmasi $32$ ga teng bo'lsa, kichik sonni toping.",
    "Sonlardan biri ikkinchisidan $3$ marta katta. Bu ikkita son "
    "ayirmasi $24$ ga teng bo'lsa, kichik sonni toping.",
    "Uchta ketma-ket natural sonlarning yig'indisi $150$ ga teng. "
    "Bu sonlardan kattasini toping.",
    "Uchta ketma-ket natural sonlarning yig'indisi $210$ ga teng. "
    "Bu sonlardan kichigini toping.",
    "Uchta ketma-ket toq sonlarning yig'indisi $51$ ga teng. "
    "Bu sonlardan kichigini toping.",
    "Uchta ketma-ket toq sonlarning yig'indisi $75$ ga teng. "
    "Bu sonlardan kattasini toping.",
    "To'rtta ketma-ket toq sonlarning yig'indisi $64$ ga teng. "
    "Bu sonlardan kattasini toping.",
    "Beshta ketma-ket juft sonlarning yig'indisi $100$ ga teng. "
    "Bu sonlardan kattasini toping.",
    "Beshta ketma-ket juft sonlarning yig'indisi $150$ ga teng. "
    "Bu sonlardan kichigini toping.",
    "Ikkita ketma-ket natural sonlarning kvadratlari ayirmasi $35$ ga "
    "teng. Bu sonlardan kattasini toping.",
    # ── 272-bet, 14--24 ───────────────────────────────────────
    "Ikkita ketma-ket juft natural sonlarning kvadratlari ayirmasi "
    "$76$ ga teng. Bu sonlardan kichigini toping.",
    "Ikkita ketma-ket toq natural sonlarning kvadratlari ayirmasi "
    "$48$ ga teng. Bu sonlardan kattasini toping.",
    "Teng yonli uchburchakning perimetri $35$ ga teng. Agar "
    "uchburchakning yon tomoni asosidan $5$ ga kichik bo'lsa, "
    "uchburchak asosining uzunligini toping.",
    "Teng yonli uchburchakning perimetri $70$ ga teng. Agar "
    "uchburchakning yon tomoni asosidan $5$ ga katta bo'lsa, "
    "uchburchak asosining uzunligini toping.",
    "Teng yonli uchburchakning yon tomoni asosidan $2$ marta uzun. "
    "Agar uchburchakning perimetri $45$ ga teng bo'lsa, uchburchak "
    "asosining uzunligini toping.",
    "Teng yonli uchburchakning yon tomoni uzunligi asosi uzunligining "
    r"$\dfrac{3}{4}$ qismiga teng. Agar uchburchakning perimetri $100$ "
    "ga teng bo'lsa, uchburchak yon tomonining uzunligini toping.",
    "To'g'ri to'rtburchakning bo'yi enidan $3$ marta uzun. Agar "
    "to'rtburchakning perimetri $56$ ga teng bo'lsa, uning yuzini "
    "toping.",
    "To'g'ri to'rtburchakning bo'yi enidan $5$ marta uzun. Agar "
    "to'rtburchakning perimetri $72$ ga teng bo'lsa, uning yuzini "
    "toping.",
    "To'g'ri to'rtburchakning bo'yi enidan $3$ ga katta. Agar "
    "to'rtburchakning perimetri $26$ ga teng bo'lsa, uning yuzini "
    "toping.",
    "To'g'ri to'rtburchakning bo'yi enidan $7$ ga katta. Agar "
    "to'rtburchakning perimetri $30$ ga teng bo'lsa, uning yuzini "
    "toping.",
    "Eni $150$ metr bo'lgan to'g'ri to'rtburchak shaklidagi yer "
    "maydoni chegarasi bo'ylab panjara tortildi. Agar panjaraning "
    "uzunligi $800$ metr bo'lsa, bu maydon bo'yining uzunligini "
    "toping.",
]

# ── 273-bet, 25--34 ───────────────────────────────────────────
MASALALAR += [
    "Bo'yi enidan $2$ marta uzun bo'lgan to'g'ri to'rtburchak "
    "shaklidagi yer maydonning chegarasi bo'ylab ariq qazildi. Agar "
    "ariqning uzunligi $1500$ metr bo'lsa, bu maydon enining "
    "uzunligini toping.",
    r"Qiymati $\dfrac{3}{4}$ ga teng bo'lgan kasrning surati va "
    r"maxrajiga $5$ soni qo'shilsa, uning qiymati $\dfrac{4}{5}$ ga "
    r"teng bo'ladi. Berilgan kasrning maxrajini toping.",
    r"Qiymati $\dfrac{2}{3}$ ga teng bo'lgan kasrning surati va "
    r"maxrajiga $6$ soni qo'shilsa, uning qiymati $\dfrac{8}{11}$ ga "
    r"teng bo'ladi. Berilgan kasrning maxrajini toping.",
    r"Qiymati $\dfrac{5}{8}$ ga teng bo'lgan kasrning suratidan $2$ ni "
    r"ayirib, maxrajiga $4$ ni qo'shsak, uning qiymati $\dfrac{2}{5}$ "
    r"ga teng bo'ladi. Berilgan kasrning maxrajini toping.",
    r"Qiymati $\dfrac{3}{5}$ ga teng bo'lgan kasrning suratidan $2$ ni "
    r"ayirib, maxrajiga $5$ ni qo'shsak, uning qiymati $\dfrac{2}{5}$ "
    r"ga teng bo'ladi. Berilgan kasrning maxrajini toping.",
    r"Yo'lovchi yo'lning $\dfrac{1}{3}$ qismini bosib o'tganidan "
    r"keyin, yo'lning yarmigacha yana $2$ km masofa qoldi. Butun "
    r"yo'lning uzunligini toping.",
    r"Yo'lovchi yo'lning $\dfrac{1}{4}$ qismini bosib o'tganidan "
    r"keyin, yo'lning yarmigacha yana $3$ km masofa qoldi. Butun "
    r"yo'lning uzunligini toping.",
    r"Yo'lovchi yo'lning $\dfrac{2}{5}$ qismini bosib o'tganidan "
    r"keyin, yo'lning yarmigacha yana $4$ km masofa qoldi. Butun "
    r"yo'lning uzunligini toping.",
    r"Yo'lovchi yo'lning $\dfrac{4}{9}$ qismini bosib o'tganidan "
    r"keyin, yo'lning yarmigacha yana $1$ km masofa qoldi. Butun "
    r"yo'lning uzunligini toping.",
    r"Suv solingan idishning $\dfrac{1}{5}$ qismi bo'sh. Agar idishdan "
    r"$20$ litr suv olinsa, uning $\dfrac{1}{4}$ qismi bo'sh bo'ladi. "
    r"Idishning sig'imini toping.",
]

# ── 274-bet, 35--44 ───────────────────────────────────────────
MASALALAR += [
    r"Suv solingan idishning $\dfrac{1}{4}$ qismi bo'sh. Agar idishdan "
    r"$50$ litr suv olinsa, uning $\dfrac{1}{3}$ qismi bo'sh bo'ladi. "
    r"Idishning sig'imini toping.",
    "O'g'ilning yoshi otasining yoshidan $24$ ga kichik. Yana $18$ "
    "yildan keyin otaning yoshi o'g'lining yoshidan $2$ marta katta "
    "bo'ladi. O'g'ilning hozirgi yoshini toping.",
    "O'g'ilning yoshi otasining yoshidan $22$ ga kichik. Yana $14$ "
    "yildan keyin otaning yoshi o'g'lining yoshidan $2$ marta katta "
    "bo'ladi. O'g'ilning hozirgi yoshini toping.",
    "Akaning yoshi ukasining yoshidan $10$ ga katta. $2$ yildan keyin "
    "akaning yoshi ukasining yoshidan $3$ marta katta bo'ladi. "
    "Aka-ukalarning hozirgi yoshlari yig'indisini toping.",
    "Akaning yoshi ukasining yoshidan $10$ ga katta. $6$ yildan keyin "
    "akaning yoshi ukasining yoshidan $2$ marta katta bo'ladi. "
    "Aka-ukalarning hozirgi yoshlari yig'indisini toping.",
    "Ali Validan $6$ yoshga katta. $3$ yil oldin ularning yoshlari "
    "yig'indisi $24$ ga teng edi. Ali hozir necha yoshda?",
    "Ali Validan $8$ yoshga katta. $5$ yil oldin ularning yoshlari "
    "yig'indisi $22$ ga teng edi. Ali hozir necha yoshda?",
    "Onasi va qizining yoshlari yig'indisi $50$ ga teng. $3$ yil oldin "
    "qizining yoshi onasining yoshidan $3$ marta kichik edi. Qizining "
    "hozirgi yoshini toping.",
    "Onasi va qizining yoshlari yig'indisi $52$ ga teng. $6$ yil oldin "
    "qizining yoshi onasining yoshidan $4$ marta kichik edi. Qizining "
    "hozirgi yoshini toping.",
    "$60$ yoshli boboning yoshi $4$ ta nevarasi yoshlari yig'indisidan "
    "$4$ marta katta. Necha yildan keyin boboning yoshi nabiralari "
    "yoshlari yig'indisiga teng bo'ladi?",
]


# 52-masalaning chizmasi: ABCD tashqi, KLMN ichki kvadrat; to'rt
# tomondan 2 sm oraliq, oraliq soha bo'yalgan (kitobdagidek).
CHIZMA_52 = r"""\begin{tikzpicture}[x=1cm,y=1cm,line width=0.5pt]
  \fill[black!10] (0,0) rectangle (5,5);
  \fill[white] (1.4,1.4) rectangle (3.6,3.6);
  \draw (0,0) rectangle (5,5);
  \draw (1.4,1.4) rectangle (3.6,3.6);
  \node[anchor=south east] at (0,5) {$B$};
  \node[anchor=south west] at (5,5) {$C$};
  \node[anchor=north east] at (0,0) {$A$};
  \node[anchor=north west] at (5,0) {$D$};
  \node[anchor=south east] at (1.4,3.6) {$L$};
  \node[anchor=south west] at (3.6,3.6) {$M$};
  \node[anchor=north east] at (1.4,1.4) {$K$};
  \node[anchor=north west] at (3.6,1.4) {$N$};
  \draw[<->] (2.5,5) -- (2.5,3.6) node[midway,right]{\tiny 2 cm};
  \draw[<->] (2.5,1.4) -- (2.5,0) node[midway,right]{\tiny 2 cm};
  \draw[<->] (0,2.5) -- (1.4,2.5) node[midway,above]{\tiny 2 cm};
  \draw[<->] (3.6,2.5) -- (5,2.5) node[midway,above]{\tiny 2 cm};
\end{tikzpicture}"""

# ── 275-bet, 45--52 ───────────────────────────────────────────
MASALALAR += [
    "$60$ yoshli boboning yoshi $3$ ta nabirasi yoshlari yig'indisidan "
    "$2$ marta katta. Necha yildan keyin boboning yoshi nabiralari "
    "yoshlari yig'indisiga teng bo'ladi?",
    "Jamg'armadagi pul $5$ kishiga bo'lib berilishi rejalashtirilgan "
    "edi, amalda esa $6$ kishiga bo'lib berildi. Natijada har bir kishi "
    "rejadagidan $1\\,000\\,000$ so'm kam pul oldi. Jamg'armaning "
    "miqdorini aniqlang.",
    "Jamg'armadagi pul $6$ kishiga bo'lib berilishi rejalashtirilgan "
    "edi, amalda esa $8$ kishiga bo'lib berildi. Natijada har bir kishi "
    "rejadagidan $500\\,000$ so'm kam pul oldi. Jamg'armaning "
    "miqdorini aniqlang.",
    "$10$ ta o'quvchi pul yig'ib koptok sotib olishmoqchi bo'lishdi. "
    "Lekin yana $2$ ta o'quvchi qo'shilib, jami $12$ o'quvchidan pul "
    "yig'ildi. Natijada har bir o'quvchi $4000$ so'mdan kam pul bergan "
    "bo'lsa, koptok necha so'm bo'lgan?",
    "$9$ ta o'quvchi pul yig'ib koptok sotib olishmoqchi bo'lishdi. "
    "Lekin yana $3$ ta o'quvchi qo'shilib, jami $12$ o'quvchidan pul "
    "yig'ildi. Natijada har bir o'quvchi $3000$ so'mdan kam pul bergan "
    "bo'lsa, koptok necha so'm bo'lgan?",
    "Zavod reja bo'yicha buyurtmani $12$ kunda bajarishi kerak edi. "
    "Lekin kuniga rejadagidan $5$ ta ortiqcha mahsulot tayyorlab, "
    "buyurtmani $10$ kunda bajaribgina qolmay, yana $10$ ta ortiqcha "
    "mahsulot tayyorlashga ham ulgurdi. Zavod reja bo'yicha qancha "
    "mahsulot tayyorlashi kerak edi?",
    "Zavod reja bo'yicha buyurtmani $20$ kunda bajarishi kerak edi. "
    "Lekin kuniga rejadagidan $5$ ta ortiqcha mahsulot tayyorlab, "
    "buyurtmani $17$ kunda bajaribgina qolmay, yana $10$ ta ortiqcha "
    "mahsulot tayyorlashga ham ulgurdi. Zavod reja bo'yicha qancha "
    "mahsulot tayyorlashi kerak edi?",
    "Chizmada $ABCD$ va $KLMN$ kvadratlar berilgan. Agar bo'yalgan "
    "soha yuzi $48$ $cm^{2}$ ga teng bo'lsa, katta kvadratning tomonini "
    "toping.\\chizma{" + CHIZMA_52 + "}",
]


def _ichma_ich(kegn: float, ken: float, bal: float,
               ich_x: float, ich_y: float, ich_k: float, ich_b: float,
               tashqi: str, ichki: str, oraliq: list[str]) -> str:
    r"""Ichma-ich ikki to'rtburchak: oraliq soha bo'yalgan.

    `tashqi`/`ichki` -- burchak yorliqlari (chapdan yuqoridan soat
    strelkasi bo'yicha: yuqori-chap, yuqori-o'ng, past-o'ng, past-chap).
    `oraliq` -- yuqori, past, chap, o'ng oraliq yozuvlari.
    """
    yuq, past, chap, ong = oraliq
    a, b, c, d = tashqi
    e, f, g, h = ichki
    return r"""\begin{tikzpicture}[x=1cm,y=1cm,line width=0.5pt]
  \fill[black!10] (0,0) rectangle (%(ken)s,%(bal)s);
  \fill[white] (%(ix)s,%(iy)s) rectangle (%(ix2)s,%(iy2)s);
  \draw (0,0) rectangle (%(ken)s,%(bal)s);
  \draw (%(ix)s,%(iy)s) rectangle (%(ix2)s,%(iy2)s);
  \node[anchor=south east] at (0,%(bal)s) {$%(a)s$};
  \node[anchor=south west] at (%(ken)s,%(bal)s) {$%(b)s$};
  \node[anchor=north west] at (%(ken)s,0) {$%(c)s$};
  \node[anchor=north east] at (0,0) {$%(d)s$};
  \node[anchor=south east] at (%(ix)s,%(iy2)s) {$%(e)s$};
  \node[anchor=south west] at (%(ix2)s,%(iy2)s) {$%(f)s$};
  \node[anchor=north west] at (%(ix2)s,%(iy)s) {$%(g)s$};
  \node[anchor=north east] at (%(ix)s,%(iy)s) {$%(h)s$};
  \draw[<->] (%(om)s,%(bal)s) -- (%(om)s,%(iy2)s) node[midway,right]{\tiny %(yuq)s};
  \draw[<->] (%(om)s,%(iy)s) -- (%(om)s,0) node[midway,right]{\tiny %(past)s};
  \draw[<->] (0,%(ov)s) -- (%(ix)s,%(ov)s) node[midway,above]{\tiny %(chap)s};
  \draw[<->] (%(ix2)s,%(ov)s) -- (%(ken)s,%(ov)s) node[midway,above]{\tiny %(ong)s};
\end{tikzpicture}""" % {
        "ken": ken, "bal": bal, "ix": ich_x, "iy": ich_y,
        "ix2": ich_x + ich_k, "iy2": ich_y + ich_b,
        "om": ich_x + ich_k / 2, "ov": ich_y + ich_b / 2,
        "a": a, "b": b, "c": c, "d": d,
        "e": e, "f": f, "g": g, "h": h,
        "yuq": yuq, "past": past, "chap": chap, "ong": ong,
    }


CHIZMA_53 = _ichma_ich(0, 5.4, 4.6, 0.9, 1.4, 3.6, 1.8,
                       "BCDA", "LMNK", ["2 cm", "2 cm", "1 cm", "1 cm"])
CHIZMA_54 = _ichma_ich(0, 5.6, 4.2, 1.8, 0.9, 2.0, 2.4,
                       "BCDA", "LMNK", ["1 cm", "1 cm", "2 cm", "2 cm"])

# 55: ichkarida IKKI kvadrat yonma-yon (KLMN va MNPQ).
CHIZMA_55 = r"""\begin{tikzpicture}[x=1cm,y=1cm,line width=0.5pt]
  \fill[black!10] (0,0) rectangle (6.4,4.2);
  \fill[white] (1.8,0.9) rectangle (4.6,3.3);
  \draw (0,0) rectangle (6.4,4.2);
  \draw (1.8,0.9) rectangle (4.6,3.3);
  \draw (3.2,0.9) -- (3.2,3.3);
  \node[anchor=south east] at (0,4.2) {$B$};
  \node[anchor=south west] at (6.4,4.2) {$C$};
  \node[anchor=north west] at (6.4,0) {$D$};
  \node[anchor=north east] at (0,0) {$A$};
  \node[anchor=south east] at (1.8,3.3) {$L$};
  \node[anchor=south] at (3.2,3.3) {$M$};
  \node[anchor=south west] at (4.6,3.3) {$Q$};
  \node[anchor=north east] at (1.8,0.9) {$K$};
  \node[anchor=north] at (3.2,0.9) {$N$};
  \node[anchor=north west] at (4.6,0.9) {$P$};
  \draw[<->] (2.5,4.2) -- (2.5,3.3) node[midway,right]{\tiny 1 cm};
  \draw[<->] (2.5,0.9) -- (2.5,0) node[midway,right]{\tiny 1 cm};
  \draw[<->] (0,2.1) -- (1.8,2.1) node[midway,above]{\tiny 2 cm};
  \draw[<->] (4.6,2.1) -- (6.4,2.1) node[midway,above]{\tiny 2 cm};
\end{tikzpicture}"""

# 56: o'ng qirrada uchta kvadrat ustma-ust (12 + 18 + 26 = 56).
CHIZMA_56 = r"""\begin{tikzpicture}[x=0.09cm,y=0.09cm,line width=0.5pt]
  \draw (0,0) rectangle (56,56);
  \draw (44,56) -- (44,44) -- (56,44);
  \draw (38,44) -- (38,26) -- (56,26);
  \draw (30,26) -- (30,0);
  \node[anchor=south east] at (0,56) {$B$};
  \node[anchor=south] at (44,56) {$E$};
  \node[anchor=south west] at (56,56) {$C$};
  \node[anchor=south east] at (38,44) {$L$};
  \node[anchor=north west] at (44,44) {$F$};
  \node[anchor=west] at (56,44) {$K$};
  \node[anchor=south east] at (30,26) {$P$};
  \node[anchor=north west] at (38,26) {$M$};
  \node[anchor=west] at (56,26) {$N$};
  \node[anchor=north east] at (0,0) {$A$};
  \node[anchor=north] at (30,0) {$Q$};
  \node[anchor=north west] at (56,0) {$D$};
  \draw[<->] (0,50) -- (44,50) node[midway,below]{\tiny 44};
  \draw[<->] (0,35) -- (38,35) node[midway,below]{\tiny $x$};
  \draw[<->] (0,13) -- (30,13) node[midway,below]{\tiny 30};
  \draw[<->] (-6,0) -- (-6,56) node[midway,left]{\tiny 56};
\end{tikzpicture}"""

# 57: uchta to'g'ri to'rtburchak zinapoya shaklida, o'ng qirra umumiy.
CHIZMA_57 = r"""\begin{tikzpicture}[x=0.16cm,y=0.16cm,line width=0.5pt]
  \fill[black!10] (0,0) rectangle (25,18);
  \fill[black!10] (5,18) rectangle (25,30);
  \fill[black!10] (15,30) rectangle (25,36);
  \draw (0,0) rectangle (25,18);
  \draw (5,18) rectangle (25,30);
  \draw (15,30) rectangle (25,36);
  \node[anchor=south east] at (0,18) {$B$};
  \node[anchor=north west] at (25,18) {$C$};
  \node[anchor=north east] at (0,0) {$A$};
  \node[anchor=north west] at (25,0) {$D$};
  \node[anchor=north west] at (5,18) {$P$};
  \node[anchor=south east] at (5,30) {$Q$};
  \node[anchor=north west] at (25,30) {$R$};
  \node[anchor=north east] at (15,30) {$K$};
  \node[anchor=south east] at (15,36) {$L$};
  \node[anchor=south west] at (25,36) {$M$};
  \node[anchor=south] at (20,36) {\tiny 10};
  \node[anchor=south] at (10,30) {\tiny 10};
  \node[anchor=south] at (2.5,18) {\tiny 5};
  \node[anchor=west] at (25,33) {\tiny $x$};
  \node[anchor=west] at (25,24) {\tiny $2x$};
  \node[anchor=west] at (25,9) {\tiny $3x$};
\end{tikzpicture}"""

# ── 276-bet, 53--59 ───────────────────────────────────────────
MASALALAR += [
    "Chizmada $ABCD$ kvadrat va $KLMN$ to'g'ri to'rtburchak "
    "tasvirlangan. Agar bo'yalgan soha yuzi $28$ $cm^{2}$ ga teng "
    "bo'lsa, kvadratning tomonini toping.\\chizma{" + CHIZMA_53 + "}",
    "Chizmada $ABCD$ to'g'ri to'rtburchak va $KLMN$ kvadrat "
    "tasvirlangan. Agar bo'yalgan soha yuzi $20$ $cm^{2}$ ga teng "
    "bo'lsa, to'g'ri to'rtburchakning perimetrini toping."
    "\\chizma{" + CHIZMA_54 + "}",
    "Chizmada $ABCD$ to'g'ri to'rtburchak va $KLMN$, $MNPQ$ kvadratlar "
    "tasvirlangan. Bo'yalgan soha yuzi $24$ $cm^{2}$ ga teng bo'lsa, "
    "to'g'ri to'rtburchak perimetrini toping."
    "\\chizma{" + CHIZMA_55 + "}",
    "Agar chizmada $ABCD$, $CEFK$, $KLMN$, $NPQD$ kvadratlar "
    "tasvirlangan bo'lsa, $x$ ni toping.\\chizma{" + CHIZMA_56 + "}",
    "$ABCD$, $CPQR$, $RKLM$ to'g'ri to'rtburchaklar bo'lib, bo'yalgan "
    "soha yuzi $250$ bo'lsa, $x$ ni toping.\\chizma{" + CHIZMA_57 + "}",
    "Ikki sonning yig'indisi $31$ ga, ayirmasi $11$ ga teng. Bu "
    "sonlardan kichigini toping.",
    "Ikki sonning yig'indisi $72$ ga teng. Kattasining kichigiga "
    "nisbati $11$ ga teng. Bu sonlardan kichigini toping.",
]

# ── 277-bet, 60--68 ───────────────────────────────────────────
MASALALAR += [
    "Ikki sonning yig'indisi $40$ ga, kvadratlarining ayirmasi $800$ ga "
    "teng. Bu sonlardan kattasini toping.",
    "Ikki sonning ayirmasi $10$ ga, kvadratlarining ayirmasi $500$ ga "
    "teng. Bu sonlardan kichigini toping.",
    "Ikki sonning yig'indisi $50$ ga teng. Birinchi sonning "
    "ikkilanganidan ikkinchi son ayirilsa, ayirma $40$ ga teng "
    "bo'ladi. Bu sonlarni toping.",
    "Ikki sonning yig'indisi $60$ ga teng. Agar birinchi sondan "
    "ikkinchi sonning ikkilangani ayirilsa, ayirma $24$ ga teng "
    "bo'ladi. Bu sonlarni toping.",
    "$3$ ta daftar va $5$ ta ruchkaning birgalikdagi bahosi $25000$ "
    "so'm, $2$ ta daftar va $3$ ta ruchkaning birgalikdagi bahosi esa "
    "$16000$ so'm bo'lsa, daftarning narxini toping.",
    "$3$ ta daftar va $1$ ta ruchkaning birgalikdagi bahosi $20000$ "
    "so'm. $4$ ta daftar va $3$ ta ruchkaning birgalikdagi bahosi esa "
    "$30000$ so'm bo'lsa, daftarning narxini toping.",
    "Malikadagi pul $13$ ta qora qalam va $5$ ta rangli qalamni yoki "
    "$9$ ta qora qalam va $7$ ta rangli qalamni sotib olishga yetadi. "
    "Agar $1$ ta qora qalam va $1$ ta rangli qalamning birgalikdagi "
    "bahosi $3000$ so'm bo'lsa, rangli qalam necha so'm?",
    "Malikadagi pul $9$ ta qora qalam va $4$ ta rangli qalamni yoki "
    "$7$ ta qora qalam va $5$ ta rangli qalamni sotib olishga yetadi. "
    "Agar $1$ ta qora qalam va $1$ ta rangli qalamning bahosi "
    "birgalikdagi $4500$ so'm bo'lsa, rangli qalam necha so'm?",
    "Fermadagi otlar va tovuqlarning boshlari soni $200$ ta, oyoqlari "
    "soni $700$ bo'lsa, fermadagi otlar sonini toping.",
]

# ── 278-bet, 69--76 ───────────────────────────────────────────
MASALALAR += [
    "Fermadagi otlar va tovuqlarning boshlari soni $300$ ta, oyoqlari "
    "soni $800$ bo'lsa, fermadagi otlar sonini toping.",
    "Sahrodagi barcha tuyalarning o'rkachlari soni $110$ ta. Agar $2$ "
    "o'rkachli tuyalar soni $1$ o'rkachli tuyalar sonidan $10$ taga "
    "ko'p bo'lsa, $2$ o'rkachli tuyalar sonini toping? (Tuyalar $1$ "
    "yoki $2$ o'rkachli bo'ladi)",
    "Sahrodagi barcha tuyalarning o'rkachlari soni soni $160$ ta. Agar "
    "$2$ o'rkachli tuyalar soni $1$ o'rkachli tuyalar sonidan $20$ "
    "taga ko'p bo'lsa, $2$ o'rkachli tuyalar sonini toping. (Tuyalar "
    "$1$ yoki $2$ o'rkachli bo'ladi)",
    "Qiymati $60$ so'm bo'lgan $3$ so'mlik va $5$ so'mlik tangalar "
    "bor. Agar $3$ so'mlik va $5$ so'mlik tangalar sonlari o'zaro "
    "almashgan holatda bo'lganda edi, ularning qiymati $68$ so'm "
    "bo'lgan bo'lar edi. Jami tangalar sonini toping.",
    "Qiymati $57$ so'm bo'lgan $3$ so'mlik va $5$ so'mlik tangalar "
    "bor. Agar $3$ so'mlik va $5$ so'mlik tangalar sonlari o'zaro "
    "almashgan holatda bo'lganda edi, ularning qiymati $63$ so'm "
    "bo'lgan bo'lar edi. Jami tangalar sonini toping.",
    "Ikki xonali sonning raqamlari yig'indisi $7$ ga teng. Agar bu "
    "songa $9$ soni qo'shilsa, raqamlari teskari tartibda yozilgan ikki "
    "xonali son hosil bo'ladi. Berilgan sonni toping.",
    "Ikki xonali sonning raqamlari yig'indisi $8$ ga teng. Agar bu "
    "songa $18$ soni qo'shilsa, raqamlari teskari tartibda yozilgan "
    "ikki xonali son hosil bo'ladi. Berilgan sonni toping.",
    "Ikki xonali sonning raqamlari yig'indisi $6$ ga teng. Agar bu "
    "sondan $18$ soni ayirilsa, berilgan sonning raqamlari teskari "
    "tartibda yozilgan son hosil bo'ladi. Berilgan sonni toping.",
]

# ── 279-bet, 77--84 ───────────────────────────────────────────
MASALALAR += [
    "Ikki xonali sonning raqamlari yig'indisi $8$ ga teng. Agar bu "
    "sondan $36$ soni ayirilsa, berilgan sonning raqamlari teskari "
    "tartibda yozilgan son hosil bo'ladi. Berilgan sonni toping.",
    "Ikki xonali sonning o'nlar xonasidagi raqami birlar xonasidagi "
    "raqamidan $2$ ga katta. Bu songa uning raqamlari teskari tartibda "
    "yozilgan son qo'shilsa, yig'indi $132$ ga teng bo'ladi. Berilgan "
    "sonni toping.",
    "Ikki xonali sonning o'nlar xonasidagi raqami birlar xonasidagi "
    "raqamidan $3$ ga katta. Bu songa uning raqamlari teskari tartibda "
    "yozilgan son qo'shilsa, yig'indi $121$ ga teng bo'ladi. Berilgan "
    "sonni toping.",
    "Ikki buyumning birgalikdagi bahosi $25000$ so'm edi. Birinchi "
    "buyumning narxi $20\%$ ga, ikkinchi buyumning narxi $30\%$ ga "
    "oshganidan keyin, ularning birgalikdagi bahosi $31000$ so'm "
    "bo'ldi. Buyumlarning dastlabki bahosini toping.",
    "Ikki buyumning birgalikdagi bahosi $30000$ so'm edi. Birinchi "
    "buyumning narxi $50\%$ ga, ikkinchi buyumning narxi $25\%$ ga "
    "oshganidan keyin, ularning birgalikdagi bahosi $40000$ so'm "
    "bo'ldi. Buyumlarning dastlabki narxlarini toping.",
    "Ikki buyumning birgalikdagi bahosi $50000$ so'm edi. Birinchi "
    "buyumning narxi $25\%$ ga kamayib, ikkinchi buyumning narxi "
    "$50\%$ ga oshganidan keyin ularning birgalikdagi bahosi $45000$ "
    "so'm bo'ldi. Buyumlarning dastlabki narxlarini toping.",
    "Ikki buyumning birgalikdagi bahosi $70000$ so'm edi. Birinchi "
    "buyumning narxi $20\%$ ga kamayib, ikkinchi buyumning narxi "
    "$25\%$ ga oshganidan keyin ularning birgalikdagi bahosi $65000$ "
    "so'm bo'ldi. Buyumlarning dastlabki narxlarini toping.",
    "Uch kishining o'rtacha yoshi $20$ ga teng. Agar ulardan kattasi "
    "eng kichigidan $10$ yoshga, boshqasidan esa $5$ yoshga katta "
    "bo'lsa, ularning har biri necha yoshda?",
]

# ── 280-bet, 85--92 ───────────────────────────────────────────
MASALALAR += [
    "Uch kishining o'rtacha yoshi $30$ ga teng. Agar ulardan kattasi "
    "eng kichigidan $20$ yoshga, boshqasidan esa $10$ yoshga katta "
    "bo'lsa, ularning har biri necha yoshda.",
    "$x,y,z$ sonlar yig'indisi $90$ ga teng. $x$ soni $y$ dan "
    "qanchaga ortiq bo'lsa, $y$ soni ham $z$ dan shunchaga ortiq. "
    "$y$ ni toping.",
    "$x,y,z$ sonlar yig'indisi $240$ ga teng. $x$ soni $y$ dan "
    "qanchaga ortiq bo'lsa, $y$ soni ham $z$ dan shunchaga ortiq. "
    "$y$ ni toping.",
    "Uchburchak, to'rtburchak va beshburchaklarning jami soni $12$ ta. "
    "Beshburchaklar va uchburchaklarning soni birgalikda "
    "to'rtburchaklar sonidan $2$ marta ko'p. Agar barcha figuralarning "
    "uchlari soni $52$ ta bo'lsa, beshburchaklar sonini toping.",
    "Uchta yashikda yong'oq bor. Birinchi yashikdagi yong'oqlar "
    "og'irligi qolgan yashiklardagi jami yong'oqlar og'irligidan $6$ "
    "kg kam. Ikkinchi yashikdagi yong'oqlar og'irligi esa qolgan "
    "yashikdagi jami yong'oqlar og'irligidan $10$ kg kam. Uchinchi "
    "yashikda qancha yong'oq bor?",
    "Bir nechta uylardagi jami xonalar soni $78$ ta. Agar uylar $4$ va "
    "$7$ xonali bo'lsa, $7$ xonali uylar soni nechta bo'lishi mumkin?",
    "Daftar $1200$ so'm, ruchka $1000$ so'm turadi. O'quvchi bir "
    "nechta daftar va ruchka sotib olib, xarid uchun $10000$ so'm "
    "to'ladi. O'quvchi nechta ruchka sotib olgan?",
    "Kitob $41000$ so'm, daftar $10000$ so'm turadi. O'quvchi bir "
    "nechta kitob va daftar sotib olib, xarid uchun $143000$ so'm "
    "to'ladi. O'quvchi nechta kitob sotib olgan?",
]

# ── 281-bet, 93--100 ("Iqtidorli o'quvchilar uchun" 93 dan) ───
MASALALAR += [
    "Uchta sonning yig'indisi $56$ ga teng. Agar birinchi sonni "
    "ikkinchisiga bo'lsak, bo'linma $3$ ga va qoldiq $8$ ga teng "
    "bo'ladi. Ikkinchi sonni uchinchi songa bo'lsak, bo'linma $2$ ga "
    "va qoldiq $3$ ga teng bo'ladi. Bu sonlarni toping.",
    "Uchta sonning yig'indisi $78$ ga teng. Agar birinchi sonni "
    "ikkinchisiga bo'lsak, bo'linma $4$ ga va qoldiq $8$ ga teng "
    "bo'ladi. Ikkinchi sonni uchinchi songa bo'lsak, bo'linma $2$ ga "
    "va qoldiq $3$ ga teng bo'ladi. Bu sonlarni toping.",
    "Aka va ukaning yoshlari yig'indi $32$ ga teng. Ukaning yoshi "
    "akaning hozirgi yoshiga teng bo'lganda, ularning yoshlari "
    "yig'indisi $48$ ga teng bo'ladi. Aka va ukaning hozirgi yoshini "
    "toping.",
    "Aka va ukaning yoshlari yig'indi $36$ ga teng. Ukaning yoshi "
    "akaning hozirgi yoshiga teng bo'lganda, ularning yoshlari "
    "yig'indisi $44$ ga teng bo'ladi. Aka va ukaning hozirgi yoshini "
    "toping.",
    "Orolda jami $30$ ta rostgo'ylar va yolg'onchilar yashar edi. "
    "Oroldan bir qancha yolg'onchilar ko'chib ketdi va ketganlardan "
    "ikki marta ko'p rostgo'ylar ko'chib keldi. Shundan so'ng oroldagi "
    "yolg'onchilar soni rostgo'ylar sonidan ikki marta ko'p bo'lib "
    "qoldi. Dastlab oroldagi yolg'onchilar soni rostgo'ylar sonidan "
    "nechtaga ko'p edi?",
    "Sinfdagi o'quvchilar soni $26$ ta edi. Sinfdan bir nechta qiz "
    "boshqa sinfga o'tdi va ketgan qizlardan ikki marta ko'p sondagi "
    "o'g'il bolalar sinfga kelib qo'shildi. Shundan so'ng sinfdagi "
    "o'g'il bolalar soni qizlar sonidan $2$ marta ko'p bo'lib qoldi. "
    "Dastlab sinfdagi o'g'il bolalar soni eng ko'pi bilan nechta "
    "bo'lgan bo'lishi mumkin?",
    "Sitora Charosning yoshida bo'lgan vaqtda, u Charosdan $3$ marta "
    "katta bo'lgan. Charos Sitoraning hozirgi yoshiga kirgan vaqtda, "
    "Sitora $56$ yoshga to'ladi. Hozir Sitora necha yoshda?",
    "Sitora Charosning yoshida bo'lgan vaqtda, u Charosdan $2$ marta "
    "katta bo'lgan. Charos Sitoraning hozirgi yoshiga kirgan vaqtda, "
    "Sitora $48$ yoshga to'ladi. Hozir Sitora necha yoshda?",
]

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (281-bet).
IQTIDORLI = 93


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 282-betidagi JAVOBLAR bo'limi.
KALIT = [
    "$20$", "$96$", "$28$", "$8$", "$12$", "$51$", "$69$", "$15$",
    "$27$", "$19$", "$24$", "$26$", "$18$", "$18$", "$13$", "$15$",
    "$20$", "$9$", "$30$", "$147$", "$180$", "$40$", "$44$",
    "$250$ metr", "$250$ metr",
    "$20$", "$27$", "$16$", "$20$", "$12$ km", "$12$ km", "$40$ km",
    "$18$ km", "$400$ litr", "$600$ litr",
    "$6$", "$8$", "$16$", "$18$", "$18$", "$20$", "$14$", "$14$",
    "$15$", "$15$",
    "$30\\,000\\,000$", "$12\\,000\\,000$", "$240\\,000$",
    "$108\\,000$", "$240$", "$500$",
    "$8$ cm", "$6$ cm", "$20$ cm", "$24$ cm", "$38$", "$2$",
    "$10$", "$6$", "$30$", "$20$", "$30;20$", "$48;12$",
    "$5000$", "$6000$", "$2000$", "$3000$", "$150$", "$100$",
    "$40$", "$60$", "$16$", "$15$", "$34$", "$35$",
    "$42$", "$62$", "$75$", "$74$",
    "$15000;10000$", "$10000;20000$", "$40000;10000$", "$50000;20000$",
    "$25;20;15$", "$40;30;20$", "$30$", "$80$", "$6$", "$8$",
    "$2;\\ 6;\\ 10$", "$4$", "$3$", "$41;11;4$", "$60;13;5$",
    "$20;12$", "$20;16$", "$20$", "$16$", "$40$", "$36$",
]

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 23-MAVZU
%%  "Tenglama va tenglamalar sistemasi orqali yechiladigan
%%   matnli masalalar"
%%  (271-282-betlar, 100 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob23_asl.py
%%
%%  93--100-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi.
%%  52--57-masalalarda kitobda chizma bor; ular sonli hisob bilan
%%  TikZ da qayta qurilgan (javob kaliti bilan tekshirilgan).
%%
%%  Kompilyatsiya:  xelatex IDC_alg_23-mavzu_asl.tex
%% ===============================================================
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}
\usepackage{tikz}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize
              23.\ MATNLI MASALALAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}}%
  \vspace{0.6mm}}

\begin{document}
\raggedcolumns
\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""

KICHIK: dict[int, str] = {}


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s, ortiq: %s"
                         % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d"
          % sum(1 for _, x in m if "tikzpicture" in x))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
