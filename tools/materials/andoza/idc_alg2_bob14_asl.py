# -*- coding: utf-8 -*-
"""IDC "2-kitob" 14-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Matnli masalalar (1-qism)", 195--206-bet (javob kaliti
207-betda, 208-bet -- QR kod va "Qaydlar uchun" bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.
Manbadagi imlo o'ziga xosliklari ham saqlanadi (masalan
4- va 5-masaladagi "sonlaring").

CHIZMA YO'Q.

MANBA HOLATI. 100 masalaning 100 tasi ham skandan o'qildi va
kitobning 207-betidagi javob kaliti bilan hisoblab tekshirildi.
99 tasi mos --- `SOURCE_VERIFIED`.

  * 49-masala. SOURCE BUG -- kalit TO'LIQ EMAS.
    Shart: raqamlari yig'indisi 6, kvadratining raqamlari
    yig'indisi 18 bo'lgan ikki xonali sonlar. Shartni uchta son
    qanoatlantiradi:
      $24^{2}=576$ (5+7+6=18), $33^{2}=1089$ (1+0+8+9=18),
      $42^{2}=1764$ (1+7+6+4=18).
    Kitob kaliti esa faqat 33 ni beradi. Qo'shni masalalarda
    (47 --- oltita javob, 48 --- beshta javob) kitob barcha
    javoblarni sanab o'tadi, ya'ni bu 49 dagi yakka tushib
    qolish. Kalit KITOBDAGIDEK qoldirildi (o'zgartirilmadi);
    masala `KEY_MISMATCH` deb belgilanadi va HECH QACHON
    `ANSWER_KEY_ALIGNMENT_VERIFIED` bo'lmaydi.

  * 69-masala. Shartda "necha foizga kamaygan" deb so'ralgan,
    aslida narx $1{,}2\cdot0{,}9=1{,}08$, ya'ni 8% ga OSHGAN.
    Kitob kaliti "8%" --- son jihatdan to'g'ri, faqat savol
    matnidagi so'z ("kamaygan") noaniq. Matn KITOBDAGIDEK
    ko'chirildi, kalit bilan qarama-qarshilik yo'q.

95--100-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob14_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_14-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 14, 195, 206, 100
NOM = "Matnli masalalar (1-qism)"

IQTIDORLI = 95
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {}


def arifmetik(sonlar: str) -> str:
    return (r"$%s$ sonlarining o'rta arifmetigini toping." % sonlar)


def geometrik(sonlar: str) -> str:
    return (r"$%s$ sonlarining o'rta geometrigini toping." % sonlar)


def katta_son(farq: str, orta: str, soraladi: str) -> str:
    return (r"Birinchi son ikkinchi sondan %s ga katta. Agar "
            r"ularning o'rta arifmetigi %s ga teng bo'lsa, %s "
            r"toping." % (farq, orta, soraladi))


def uchta_orta(hammasi: str, ikkitasi: str) -> str:
    return (r"Uchta sonning o'rta arifmetigi %s ga teng. Ulardan "
            r"dastlabki ikkitasining o'rta arifmetigi %s ga teng "
            r"bo'lsa, uchinchi sonni toping." % (hammasi, ikkitasi))


def guruh_orta(n1: str, o1: str, n2: str, o2: str,
               jami: str) -> str:
    return (r"%s sonning o'rta arifmetigi %s ga, boshqa %s "
            r"sonning o'rta arifmetigi esa %s ga teng. Shu %s "
            r"sonning o'rta arifmetigini toping."
            % (n1, o1, n2, o2, jami))


def sinf_orta(soni: str, oldin: str, qoshildi: bool,
              keyin: str) -> str:
    if qoshildi:
        return (r"Sinfdagi %s ta o'quvchining o'rtacha o'zlashtirish "
                r"ko'rsatkichi %s ga teng edi. Yana bir o'quvchi "
                r"sinfga qo'shilganidan keyin, o'rtacha o'zlashtirish "
                r"ko'rsatkich %s ga teng bo'ldi. Yangi o'quvchining "
                r"o'zlashtirish ko'rsatkichini toping."
                % (soni, oldin, keyin))
    return (r"Sinfdagi %s ta o'quvchining o'rtacha o'zlashtirish "
            r"ko'rsatkichi %s ga teng edi. Bitta o'quvchi sinfdan "
            r"ketganidan keyin, o'rtacha o'zlashtirish ko'rsatkichi "
            r"%s ga teng bo'ldi. Sinfdan ketgan o'quvchining "
            r"o'zlashtirish ko'rsatkichini toping."
            % (soni, oldin, keyin))


def sinflar(a: str, b: str, ikkala: str) -> str:
    return (r"$A$ sinfdagi o'quvchilarning o'rtacha o'zlashtirishi "
            r"%s ga, $B$ sinfdagi o'quvchilarning o'rtacha "
            r"o'zlashtirishi %s ga, ikkala sinfdagi o'quvchilarning "
            r"o'rtacha o'zlashtirishi esa %s ga teng. $A$ sinfdagi "
            r"o'quvchilar sonining $B$ sinfdagi o'quvchilar soniga "
            r"nisbatini toping." % (a, b, ikkala))


def yigindisi(jami: str, raqam: str, ochirilsa: str) -> str:
    return (r"Yig'indisi %s ga teng bo'lgan ikki sondan biri %s "
            r"raqami bilan tugaydi. Agar bu raqam %s, ikkinchi son "
            r"hosil bo'ladi. Bu sonlarni toping."
            % (jami, raqam, ochirilsa))


def teskari_tartib(yigindi: str, qosh: str) -> str:
    return (r"Ikki xonali sonning raqamlari yig'indisi %s ga teng. "
            r"Agar bu songa %s qo'shilsa, shu raqamlar bilan ammo "
            r"teskari tartibda yozilgan son hosil bo'ladi. Bu sonni "
            r"toping." % (yigindi, qosh))


def marta_katta(marta: str) -> str:
    return (r"O'zining raqamlari yig'indisidan %s marta katta ikki "
            r"xonali sonlarni toping." % marta)


def kvadrat_raqam(yigindi: str, kvadrat: str) -> str:
    return (r"Ikki xonali sonning raqamlari yig'indisi %s ga, "
            r"kvadratining raqamlari yig'indisi esa %s ga teng. "
            r"Bu sonlarni toping." % (yigindi, kvadrat))


def almashtir(marta: str) -> str:
    return (r"Raqamlarini o'rnini almashtirganda qiymati $%s$ marta "
            r"ortadigan 2 xonali sonlarni toping." % marta)


def foiz_nisbat(fa: str, fb: str) -> str:
    return (r"$a$ sonining %s\%%i $b$ sonining %s\%%iga teng. $a$ "
            r"sonining $b$ songa nisbatini toping." % (fa, fb))


def foiz_zanjir(fa: str, fb: str) -> str:
    return (r"$a$ sonning %s\%%i $b$ ga, $b$ sonning %s\%%i $c$ ga "
            r"teng. $a$ sonning necha \%% i $c$ ga teng?"
            % (fa, fb))


def korxona(foiz: str, farq: str, kam: bool) -> str:
    return (r"Korxonadagi ishchilarning %s\%%i ayollar bo'lib, ular "
            r"erkaklardan %s nafar %s. Korxonadagi ishchilar sonini "
            r"toping." % (foiz, farq, "kam" if kam else "ko'p"))


def tannarx(narx: str, foiz: str, foyda: bool) -> str:
    return (r"Sotuvchi mahsulotni %s so'mdan sotib %s\%% %s ko'rdi. "
            r"Mahsulotning tannarxini toping."
            % (narx, foiz, "foyda" if foyda else "zarar"))


def bir_xil_foiz(marta: str, natija: str, oshdi: bool) -> str:
    fe = "oshirildi" if oshdi else "kamaytirildi"
    fn = "oshdi" if oshdi else "kamaydi"
    fs = "oshirilgan" if oshdi else "kamaygan"
    return (r"Ish haqi %s marta bir xil foizga %s. Natijada ish "
            r"haqi dastlabkisiga nisbatan %s\%% ga %s. Ish haqi har "
            r"safar necha foizga %s?" % (marta, fe, natija, fn, fs))


def ali_vali(foiz: str) -> str:
    return (r"Ali pulining %s\%% ini Valiga bersa, ularning pullari "
            r"tenglashadi. Valining puli Alining pulining necha "
            r"foizini tashkil qiladi?" % foiz)


def idish(bor: str, ozgarish: str, natija: str) -> str:
    return (r"Idishning %s\%%i suvga to'ldirilgan. Agar %s, %s. "
            r"Idishning hajmini toping." % (bor, ozgarish, natija))


def kub(foiz: str, oshirilsa: bool) -> str:
    return (r"Kubning qirrasi %s\%% ga %s, kubning hajmi qanday "
            r"o'zgaradi?" % (foiz, "oshirilsa" if oshirilsa
                             else "kamaytirilsa"))


def zina(vaqt: str, foiz: str, oshirsa: bool) -> str:
    return (r"Bir kishi zinadan %s sekundda tushdi. Agar u tezligini "
            r"%s\%% ga %s, zinadan necha sekundda tushadi?"
            % (vaqt, foiz, "oshirsa" if oshirsa else "kamaytirsa"))


def teskari_son(nima: str) -> str:
    return (r"Musbat $x$ songa teskari son %s. $x$ ni toping."
            % nima)


def natural_orta(son: str, orta: str) -> str:
    return (r"1 dan $n$ gacha natural sonlar va %s sonining o'rta "
            r"arifmetigi %s ga teng bo'lsa, $n$ ni toping."
            % (son, orta))


def daraja_geo(asos: str, boshi: str, oxirgi: str,
               orta: str) -> str:
    return (r"$%s;\ldots;%s^{n}$ va $%s$ sonlarining o'rta "
            r"geometrigi $%s$ ga teng bo'lsa, $n$ ni toping."
            % (boshi, asos, oxirgi, orta))


# ── 195-bet, 1--10 ───────────────────────────────────────────
MASALALAR: list[str] = [
    arifmetik(r"3;\ 7;\ -4\ \text{va}\ 2"),
    arifmetik(r"4;\ -9;\ 7;\ 0\ \text{va}\ 3"),
    arifmetik(r"2;\ -3;\ 5;\ 7;\ 2\ \text{va}\ 1"),
    r"$7{,}6;\ x$ va $6{,}8$ sonlaring o'rta arifmetigi $7{,}1$ "
    r"ga teng bo'lsa, $x$ ni toping.",
    r"$6{,}2;\ x$ va $5{,}4$ sonlaring o'rta arifmetigi $6{,}3$ "
    r"ga teng bo'lsa, $x$ ni toping.",
    r"$-2;\ 3{,}1;\ 7$ va $x$ sonlarining o'rta arifmetigi $x$ "
    r"ga teng bo'lsa, $x$ ni toping.",
    katta_son("3", "10", "ulardan kattasini"),
    katta_son("13", "43", "ikkinchi sonni"),
    katta_son("24", "31", "ikkinchi sonni"),
    uchta_orta("7", "5"),
]

# ── 196-bet, 11--18 ──────────────────────────────────────────
MASALALAR += [
    uchta_orta("6", "9"),
    uchta_orta(r"6{,}(3)", r"6{,}5"),
    r"$a$ va 12 sonlarining o'rta arifmetigi 18 va $b$ "
    r"sonlarining o'rta arifmetigidan 3 ga ko'p. $a$ va $b$ "
    r"sonlari ayirmasini toping.",
    r"$a$ va 24 sonlarining o'rta arifmetigi 32 va $b$ "
    r"sonlarining o'rta arifmetigidan 4 ga ko'p. $a$ va $b$ "
    r"sonlari ayirmasini toping.",
    r"$a$ va 10 sonlarining o'rta arifmetigi 20 va $b$ "
    r"sonlarining o'rta arifmetigidan 5 ga ko'p. $a$ va $b$ "
    r"sonlari ayirmasini toping.",
    guruh_orta("Uchta", "4", "2 ta", "5", "beshta"),
    guruh_orta("To'rtta", "12", "ikkita", "6", "oltita"),
    guruh_orta("To'rtta", "20", "ikkita", "14", "oltita"),
]

# ── 197-bet, 19--27 ──────────────────────────────────────────
MASALALAR += [
    sinf_orta("24", r"72\%", True, r"73 \%"),
    sinf_orta("30", "70", False, r"70{,}5"),
    sinf_orta("31", "68", False, r"68{,}5"),
    geometrik(r"12\ \text{va}\ 27"),
    geometrik(r"24;\ 15\ \text{va}\ 75"),
    geometrik(r"32;\ 18\ \text{va}\ 6"),
    geometrik(r"32;\ 50;\ 108\ \text{va}\ 75"),
    r"$2;\ 8$ va $x$ sonlarining o'rta geometrigi $x$ ga teng. "
    r"$x$ ni toping.",
    r"$8;\ 54$ va $x$ sonlarining o'rta geometrigi $x$ ga teng. "
    r"$x$ ni toping.",
]

# ── 198-bet, 28--36 ──────────────────────────────────────────
MASALALAR += [
    r"$24;\ 54$ va $x$ sonlarining o'rta geometrigi $x$ ga teng. "
    r"$x$ ni toping.",
    r"Uchta sonning o'rta geometrigi 4 ga teng. Ulardan "
    r"dastlabki ikkitasining o'rta geometrigi 8 ga teng bo'lsa, "
    r"uchinchi sonni toping.",
    r"Uchta sonning o'rta geometrigi 6 ga teng. Ulardan "
    r"dastlabki ikkitasining o'rta geometrigi esa 4 ga teng "
    r"bo'lsa, uchinchi sonni toping.",
    r"Uchta sonning o'rta geometrigi 12 ga teng. Ulardan "
    r"dastlabki ikkitasining o'rta geometrigi esa 8 ga teng "
    r"bo'lsa, uchinchi sonni toping.",
    r"Ikkita musbat sonning o'rta arifmetigi ularning o'rta "
    r"geometrigiga teng bo'lsa, bu sonlar nisbatini toping.",
    r"Ikkita musbat sonning o'rta arifmetigi ularning o'rta "
    r"geometrigidan $1{,}25$ marta ortiq. Bu sonlar nisbatini "
    r"toping.",
    r"Ikkita musbat sonning o'rta arifmetigi ularning o'rta "
    r"geometrigidan $\dfrac53$ marta ortiq. Bu sonlar nisbatini "
    r"toping.",
    sinflar(r"70\%", r"80\%", r"75{,}2\%"),
    sinflar(r"65\%", r"75\%", r"69\%"),
]

# ── 199-bet, 37--44 ──────────────────────────────────────────
MASALALAR += [
    sinflar(r"70\%", r"80\%", r"74\%"),
    yigindisi("4660", "7", "o'chirilsa"),
    yigindisi("3768", "6", "olib o'chirilsa"),
    yigindisi("4532", "0", "o'chirilsa"),
    teskari_tartib("8", "18"),
    teskari_tartib("9", "27"),
    teskari_tartib("7", "9"),
    marta_katta("6"),
]

# ── 200-bet, 45--52 ──────────────────────────────────────────
MASALALAR += [
    marta_katta("4"),
    marta_katta("7"),
    kvadrat_raqam("7", "13"),
    kvadrat_raqam("9", "18"),
    kvadrat_raqam("6", "18"),
    almashtir(r"\dfrac74"),
    almashtir(r"\dfrac83"),
    almashtir(r"\dfrac{31}{13}"),
]

# ── 201-bet, 53--60 ──────────────────────────────────────────
MASALALAR += [
    foiz_nisbat("30", "20"),
    foiz_nisbat("40", "10"),
    foiz_nisbat("50", "75"),
    foiz_zanjir("30", "20"),
    foiz_zanjir("20", "50"),
    foiz_zanjir("80", "25"),
    korxona("35", "252", True),
    korxona("44", "36", True),
]

# ── 202-bet, 61--68 ──────────────────────────────────────────
MASALALAR += [
    korxona("62", "72", False),
    r"Mahsulot narxi dastlab 30\% ga, so'ngra 20\% ga ko'tarildi. "
    r"Mahsulot narxi dastlabki narxga nisbatan necha foizga "
    r"ko'tarilgan?",
    r"Mahsulot narxi dastlab 30\% ga ko'tarildi, so'ngra 10\% ga "
    r"arzonlashdi. Mahsulot narxi dastlabki narxga nisbatan necha "
    r"foizga ko'tarilgan?",
    r"Mahsulot narxi dastlab 10\% ga, so'ngra 20\% ga "
    r"arzonlashdi. Mahsulot narxi dastlabki narxga nisbatan necha "
    r"foizga kamaygan?",
    tannarx("12600", "10", False),
    tannarx("21600", "20", True),
    tannarx("41400", "15", True),
    r"Ish haqi ikki marta 10\% dan oshirildi. Ish haqi "
    r"dastlabkisiga nisbatan necha foizga oshgan?",
]

# ── 203-bet, 69--76 ──────────────────────────────────────────
MASALALAR += [
    r"Ish haqi dastlab 20\% ga oshirildi, so'ngra 10\% ga "
    r"kamaytirildi. Ish haqi dastlabkisiga nisbatan necha foizga "
    r"kamaygan.",
    r"Ish haqi dastlab 10\%, so'ngra 20\% ga oshirildi. Ish haqi "
    r"dastlabkisiga nisbatan necha foizga oshgan?",
    ali_vali("20"),
    ali_vali("30"),
    ali_vali("10"),
    bir_xil_foiz("2", "21", True),
    bir_xil_foiz("2", "36", False),
    bir_xil_foiz("3", r"33{,}1", True),
]

# ── 204-bet, 77--84 ──────────────────────────────────────────
MASALALAR += [
    idish("30", r"idishga yana 30 litr suv solinsa",
          r"uning 50\%i to'ladi"),
    idish("40", r"idishga yana 20 litr suv solinsa",
          r"uning 50\%i to'ladi"),
    idish("60", r"idishdan 20 litr suv olinsa",
          r"idishning 20\%ida suv qoladi"),
    kub("10", True),
    kub("20", True),
    kub("10", False),
    r"Parallelepipedning eni, bo'yi va balandligi mos ravishda "
    r"10\%, 20\% va 30\% ga oshirildi. Parallelepipedning hajmi "
    r"qanday o'zgardi?",
    r"Parallelepipedning eni, bo'yi va balandligi mos ravishda "
    r"10\%, 10\% va 20\% ga kamaytirildi. Parallelepipedning "
    r"hajmi qanday o'zgardi?",
]

# ── 205-bet, 85--93 ──────────────────────────────────────────
MASALALAR += [
    r"Parallelepipedning eni 10\%ga, bo'yi 20\% ga kamaytirildi, "
    r"balandligi esa 25\% ga oshirildi. Parallelepipedning hajmi "
    r"qanday o'zgardi?",
    zina("50", "25", True),
    zina("48", "20", True),
    zina("64", "20", False),
    teskari_son(r"$x$ ning 36\% ini tashkil etadi"),
    teskari_son(r"$x$ ning 64\% ini tashkil etadi"),
    teskari_son(r"$x$ ning 121\% ini tashkil etadi"),
    teskari_son(r"$x$ dan 64\% kichik bo'lsa"),
    teskari_son(r"$x$ dan 96\% ga katta bo'lsa"),
]

# ── 206-bet, 94--100 ─────────────────────────────────────────
MASALALAR += [
    teskari_son(r"$x$ dan 125\% ga katta bo'lsa"),
    natural_orta("75", "26"),
    natural_orta("108", "17"),
    natural_orta("99", "19"),
    daraja_geo("2", "2;4", "2^{14}", "32"),
    daraja_geo("2", "2;4", "2^{36}", "256"),
    daraja_geo("3", "3;9", "3^{26}", "3^{8}"),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    list(range(19, 22)) + list(range(35, 38))
    + list(range(38, 53)) + list(range(59, 89))
    + list(range(95, 101)))}


# Kitobning 207-betidagi javoblar bo'limi (100/100).
# DIQQAT: 49-kalit to'liq emas -- yuqoridagi izohga qarang
# (SOURCE BUG, KEY_MISMATCH).
KALIT = [
    r"$2$", r"$1$", r"$\tfrac73$", r"$6{,}9$", r"$7{,}3$",
    r"$2{,}7$", r"$11{,}5$", r"$36{,}5$", r"$19$", r"$11$",
    r"$0$", r"$6$", r"$12$", r"$16$", r"$20$",
    r"$4{,}4$", r"$10$", r"$18$", r"$97\%$", r"$55{,}5\%$",
    r"$53$", r"$18$", r"$30$", r"$12\sqrt[3]{2}$", r"$60$",
    r"$4$", r"$12\sqrt3$", r"$36$", r"$1$", r"$13{,}5$",
    r"$27$", r"$1:1$", r"$1:4$", r"$1:9$", r"$12:13$",
    r"$3:2$", r"$3:2$", r"$4237;423$", r"$3426;342$",
    r"$4120;412$",
    r"$35$", r"$36$", r"$34$", r"$54$", r"$12;24;36;48$",
    r"$21;42;63;84$", r"$16;25;34;52;61;70$",
    r"$27;36;54;72;81$", r"$33$", r"$12;24;36;48$",
    r"$27$", r"$13;26;39$", r"$\tfrac23$", r"$\tfrac14$",
    r"$\tfrac32$",
    r"$6\%$", r"$10\%$", r"$20\%$", r"$840$", r"$300$",
    r"$300$", r"$56\%$", r"$17\%$", r"$28\%$", r"$14000$",
    r"$18000$", r"$36000$", r"$21\%$", r"$8\%$", r"$32\%$",
    r"$60\%$", r"$40\%$", r"$80\%$", r"$10\%$", r"$20\%$",
    r"$10\%$", r"150 litr", r"200 litr", r"50 litr",
    r"$33{,}1\%$ ga ortadi",
    r"$72{,}8\%$ ga ortadi", r"$27{,}1\%$ ga kamayadi",
    r"$71{,}6\%$ ga ortdi", r"$35{,}2\%$ ga kamaydi",
    r"$10\%$ ga kamaydi",
    r"$40$", r"$40$", r"$80$", r"$\tfrac53$", r"$\tfrac54$",
    r"$\tfrac{10}{11}$", r"$\tfrac53$", r"$\tfrac57$",
    r"$\tfrac23$", r"$2;49$",
    r"$7;26$", r"$5;32$", r"$3;6$", r"$7;8$", r"$3;12$",
]


BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 14-MAVZU
%%  "Matnli masalalar (1-qism)"
%%  (195-206-betlar, 100 masala, chizma yo'q)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob14_asl.py
%%
%%  95--100-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%  49-masala: kitob kaliti to'liq emas (SOURCE BUG).
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_14-mavzu_asl.tex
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
\definecolor{kul}{HTML}{5C6180}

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
  14.\ MATNLI MASALALAR (1-QISM)}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{1.0mm}}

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


def main() -> int:
    m = masalalar()
    if [x[0] for x in m] != list(range(1, JAMI + 1)):
        raise SystemExit("XATO: masala tartibi uzilgan.")
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali_soni = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali_soni)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
