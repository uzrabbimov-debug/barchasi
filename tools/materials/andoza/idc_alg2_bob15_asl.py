# -*- coding: utf-8 -*-
"""IDC "2-kitob" 15-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Matnli masalalar (2-qism)", 209--225-bet (javob kaliti
225--226-betda; 225-betning yuqorisida oxirgi ikkita masala,
pastida javoblar bo'limi boshlanadi).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 101 masalaning 101 tasi ham skandan o'qildi va
kitobning 225--226-betidagi javob kaliti bilan hisoblab
tekshirildi (101/101 mos) --- `SOURCE_VERIFIED`.

QO'LLANMADA BU MAVZU UCHGA BO'LINADI (15a/15b/15c): kitobning
bu mavzusi bazadagi uchta boshqa-boshqa mavzuga tegishli ---
harakat (topic 154), ish/unumdorlik (155), aralashma va
qotishma (156). Ko'chirma esa BITTA --- kitobga sodiq.

91--101-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob15_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_15-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 15, 209, 225, 101
NOM = "Matnli masalalar (2-qism)"

IQTIDORLI = 91
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {}


def poyezd(shahar: str, masofa: str, soat: str) -> str:
    return (r"Toshkentdan %sgacha bo'lgan masofa %s km. Bu masofani "
            r"tezyurar poyezd %s soatda bosib o'tadi. Tezyurar "
            r"poyezdning tezligini toping." % (shahar, masofa, soat))


def gildirak(uzunlik: str, marta: str, masofa: str) -> str:
    return (r"G'ildirak aylanasining uzunligi %s m. G'ildirak %s "
            r"marta aylanganda qancha masofani bosib o'tadi? "
            r"G'ildirak %s m masofani bosib o'tganda necha marta "
            r"aylanadi?" % (uzunlik, marta, masofa))


def quruvchi(birinchi: str, ortiq: str, qolgan: str) -> str:
    return (r"Yo'l quruvchilarning bir guruhi yo'lni A qishloqdan, "
            r"ikkinchi guruhi esa B qishloqdan bir-biriga qarab "
            r"qurib kelmoqda. Birinchi guruh %s km, ikkinchisi esa "
            r"undan %s km ortiq yo'l qurgandan so'ng yana %s km "
            r"yo'l qurilmay qoldi. A va B qishloqlar orasidagi "
            r"masofani toping." % (birinchi, ortiq, qolgan))


def yaqinlashish(v1: str, v2: str) -> str:
    return (r"A va B shaharlardan bir-biriga qarab ikkita avtomobil "
            r"yo'lga chiqdi. Agar avtomobillarning tezliklari %s "
            r"km/soat va %s km/soat bo'lsa, ular bir-biriga qanday "
            r"tezlikda yaqinlashadi?" % (v1, v2))


def uchrashuv_vaqti(masofa: str, v1: str, v2: str) -> str:
    return (r"Oralaridagi masofa %s km bo'lgan ikki shahardan "
            r"bir-biriga qarab ikkita avtomobil bir vaqtda yo'lga "
            r"chiqdi. Agar avtomobillarning tezliklari %s km/soat "
            r"va %s km/soat bo'lsa, ular qancha vaqtdan keyin "
            r"uchrashadi?" % (masofa, v1, v2))


def ikkinchi_tezlik(masofa: str, soat: str, v1: str) -> str:
    return (r"Oralaridagi masofa %s km bo'lgan ikki shahardan "
            r"bir-biriga qarab ikkita avtomobil bir vaqtda yo'lga "
            r"chiqdi va oradan %s soat vaqt o'tgandan keyin "
            r"uchrashishdi. Birinchi avtomobilning tezligi %s "
            r"km/soat bo'lsa, ikkinchi avtomobilning tezligini "
            r"toping." % (masofa, soat, v1))


def uchrashuv_joyi(masofa: str, va: str, vb: str) -> str:
    return (r"Oralaridagi masofa %s km bo'lgan A va B shaharlardan "
            r"ikkita avtomobil bir-biriga qarab bir vaqtda yo'lga "
            r"chiqdi. A shahardan chiqqan avtomobilning tezligi %s "
            r"km/soat, B shahardan chiqqan avtomobilning tezligi "
            r"esa %s km/soat bo'lsa, avtomobillar A shahardan "
            r"qanday uzoqlikdagi masofada uchrashadi?"
            % (masofa, va, vb))


def kechikkan(masofa: str, v1: str, soat: str, v2: str) -> str:
    return (r"A va B shaharlar orasidagi masofa %s km ga teng. A "
            r"shahardan B shaharga qarab tezligi %s km/soat bo'lgan "
            r"yo'lovchi poyezd yo'lga chiqdi. Oradan %s soat "
            r"o'tgach, B shahardan A shaharga qarab tezligi %s "
            r"km/soat bo'lgan yuk poyezdi yo'lga chiqdi. Poyezdlar "
            r"B shahardan qanday uzoqlikdagi masofada uchrashadi?"
            % (masofa, v1, soat, v2))


def velosipedchilar(v1: str, v2: str, soat: str) -> str:
    return (r"Tezliklari %s km/soat va %s km/soat bo'lgan ikki "
            r"velosipedchi bir vaqtda, bir joydan, bir xil "
            r"yo'nalishda yo'lga chiqdi. %s soatdan keyin ular "
            r"orasidagi masofa necha km bo'ladi?" % (v1, v2, soat))


def quvib(v1: str, soat: str, v2: str) -> str:
    return (r"Bir shahardan %s km/soat tezlik bilan yuk poyezdi va "
            r"%s soat o'tgach, shu shahardan yuk poyezdi "
            r"yo'nalishida %s km/soat tezlik bilan elektropoyezd "
            r"yo'lga chiqdi. Elektropoyezd jo'naganidan necha "
            r"soatdan keyin yuk poyezdini quvib yetadi?"
            % (v1, soat, v2))


def yetib_oldi(v1: str, keyin: str, soat: str) -> str:
    return (r"Velosipedchi shahardan soatiga %s km/soat tezlik "
            r"bilan yo'lga chiqdi. Undan %s soat keyin yo'lga "
            r"chiqqan ikkinchi velosipedchi unga %s soatda yetib "
            r"oldi. Ikkinchi velosipedchining tezligini toping."
            % (v1, keyin, soat))


def halqa(uzunlik: str, v1: str, v2: str, kim: str,
          aylana: str) -> str:
    return (r"Ikki avtomobil uzunligi %s km bo'lgan aylana halqa "
            r"bo'ylab bir nuqtadan, bir xil yo'nalishda, bir vaqtda "
            r"harakat boshlashdi. Birinchi avtomobilning tezligi %s "
            r"km/soat, ikkinchisiniki esa %s km/soat bo'lsa, necha "
            r"soatdan keyin %s %s aylana halqaga ortda qoldiradi?"
            % (uzunlik, v1, v2, kim, aylana))


def teploxod(oz: str, oqim: str, masofa: str) -> str:
    return (r"Teploxodning o'z (turg'un suvdagi) tezligi %s "
            r"km/soat. Oqimning tezligi %s km/soat. Teploxod %s km "
            r"masofani oqimga qarshi qancha vaqtda bosib o'tadi?"
            % (oz, oqim, masofa))


def vertolyot(bilan: str, qarshi: str, shamol: str) -> str:
    return (r"Vertolyot ikki qishloq orasidagi masofani shamol "
            r"yo'nalishida %s soatda, shamol yo'nalishiga qarshi "
            r"esa %s soatda uchib o'tadi. Agar shamolning tezligi "
            r"%s km/soat bo'lsa, shu qishloqlar orasidagi masofa "
            r"qancha?" % (bilan, qarshi, shamol))


def qayiq(masofa: str, soat: str, oqim: str) -> str:
    return (r"Motorli qayiq daryo oqimi bo'ylab %s km suzdi va "
            r"dastlabki manziliga qaytib keldi. Agar qayiq buning "
            r"uchun %s soat vaqt sarflagan bo'lib, daryo oqimining "
            r"tezligi %s km/soat bo'lsa, motorli qayiqning turg'un "
            r"suvdagi tezligini toping." % (masofa, soat, oqim))


def usta_qolgan(usta: str, shogird: str, kun: str) -> str:
    return (r"Usta ishni %s kunda, shogirdi esa %s kunda tugatadi. "
            r"Agar ular birgalikda %s kun ishlashsa, ishning qanday "
            r"qismi bajarilmay qoladi?" % (usta, shogird, kun))


def usta_birga(usta: str, shogird: str) -> str:
    return (r"Usta ishni %s kunda, shogirdi esa %s kunda tugatadi. "
            r"Agar ular birgalikda ishlashsa, ishni necha kunda "
            r"tugatishadi?" % (usta, shogird))


def ali_vali_ish(birga: str, ali: str) -> str:
    return (r"Ali va Vali birgalikda ishlab ishni %s kunda "
            r"tugatishdi. Agar Alining bir o'zi ishlaganda ishni %s "
            r"kunda tugata olar edi. Valining o'zi bu ishni necha "
            r"kunda tugata oladi?" % (birga, ali))


def ustalar(kun: str, yolgiz: str) -> str:
    return (r"Ustalardan har biri ishni %s kunda yakunlay oladi. "
            r"Birinchi ustaning yolg'iz o'zi %s kun ishlagandan "
            r"keyin, unga yordamlashish uchun ikkinchi usta kelib "
            r"qo'shildi. Ular birgalikda qolgan ishni necha kunda "
            r"bajara oldi?" % (kun, yolgiz))


def quvurlar(toldiradi: str, boshatadi: str) -> str:
    return (r"Basseynga ikkita quvur ochilgan bo'lib, birinchi "
            r"quvur basseynni %s soatda to'ldiradi, ikkinchisi esa "
            r"%s soatda bo'shatadi. Ikkita quvur bir vaqtda "
            r"ochilgan bo'lsa, basseyn necha soatda to'ladi?"
            % (toldiradi, boshatadi))


def quvur_farq(birga: str, farq: str) -> str:
    return (r"Basseyn ikkita quvur orqali %s soatda to'ldiriladi. "
            r"Quvurlardan biri basseynni ikkinchisiga qaraganda %s "
            r"soat tezroq to'ldiradi. Quvurlarning har biri alohida "
            r"ishlaganda basseynni necha soatda to'ldira oladi?"
            % (birga, farq))


def qotishma(foiz: str, mis: str) -> str:
    return (r"Kumush va misdan iborat qotishmaning %s\%%ini kumush "
            r"tashkil qiladi. Agar qotishmada %sg mis bo'lsa, "
            r"qotishmaning massasini aniqlang." % (foiz, mis))


def suv_qoshildi(kons: str, massa: str, suv: str) -> str:
    return (r"Konsentratsiyasi %s\%% bo'lgan %s g aralashmaga %s g "
            r"suv qo'shilsa, aralashmaning konsentratsiyasi necha "
            r"\%% bo'ladi?" % (kons, massa, suv))


def ikki_eritma(m1: str, f1: str, m2: str, f2: str) -> str:
    return (r"%s g %s\%% li eritma bilan %s g %s\%% li eritma "
            r"aralashtirilsa, necha \%% li eritma hosil bo'ladi?"
            % (m1, f1, m2, f2))


def sut(f1: str, litr: str, f2: str, natija: str) -> str:
    return (r"Yog'liligi %s\%% bo'lgan %s litr sut bilan yog'liligi "
            r"%s\%% bo'lgan necha litr sut aralashtirilsa, "
            r"yog'liligi %s\%% bo'lgan sut hosil bo'ladi?"
            % (f1, litr, f2, natija))


def meva(massa: str, oldin: str, keyin: str) -> str:
    return (r"%s kg mevaning %s\%%i suvdan iborat. Ma'lum vaqtdan "
            r"keyin bu mevadagi suvning miqdori %s\%% bo'lib qoldi. "
            r"Mevaning og'irligi necha kg bo'lib qoldi?"
            % (massa, oldin, keyin))


def tokildi(massa: str, tuz: str, ulush: str) -> str:
    return (r"%s g eritmaning %s\%%i tuzdan iborat. Eritmaning "
            r"%s\%%i to'kib yuborildi va uning o'rniga toza suv "
            r"quyildi. Hosil bo'lgan eritmaning konsentratsiyasini "
            r"toping." % (massa, tuz, ulush))


def tokildi2(massa: str, tuz: str, u1: str, u2: str) -> str:
    return (r"%s g eritmaning %s\%%i tuzdan iborat. Eritmaning "
            r"%s\%%i to'kib yuborildi va uning o'rniga toza suv "
            r"quyildi. Hosil bo'lgan eritmadan yana %s \%%i to'kib "
            r"yuborildi va uning o'rniga toza suv quyildi. Hosil "
            r"bo'lgan eritmaning konsentratsiyasini toping."
            % (massa, tuz, u1, u2))


def suv_qosh(massa: str, bor: str, kerak: str) -> str:
    return (r"%s g tuzli suvning tarkibida %s\%% tuz bor. "
            r"Eritmadagi tuzning miqdori %s\%% bo'lishi uchun necha "
            r"g toza suv qo'shish kerak?" % (massa, bor, kerak))


def buglat(massa: str, bor: str, kerak: str) -> str:
    return (r"%s g tuzli suvning tarkibida %s\%% tuz bor. "
            r"Eritmadagi tuzning miqdori %s\%% bo'lishi uchun necha "
            r"g suvni bug'lantirish kerak?" % (massa, bor, kerak))


def uchovi(t12: str, t13: str, t23: str) -> str:
    return (r"Anvar va Ahmad birgalikda ishlab qurilishni %s kunda, "
            r"Anvar va Abror birgalikda ishlab qurilishni %s kunda, "
            r"Ahmad va Abror birgalikda ishlab qurilishni %s kunda "
            r"tugata oladi. Agar uchalasi birgalikda ishlasa, "
            r"qurilishni necha kunda tugata oladi?"
            % (t12, t13, t23))


def marta_katta_tezlik(marta: str, otib: str) -> str:
    return (r"A va B shaharlardan bir-biriga qarab o'zgarmas "
            r"tezlikda ikkita avtomobil bir vaqtda yo'lga chiqdi. A "
            r"shahardan chiqqan avtomobil tezligi B shahardan "
            r"chiqqan avtomobil tezligidan %s marta katta edi. A "
            r"shahardan chiqqan avtomobil B shaharga yetib "
            r"kelganidan %s o'tib, B shahardan chiqqan avtomobil A "
            r"shaharga yetib keldi. Avtomobillar yo'lga "
            r"chiqqanlaridan qancha vaqt o'tib uchrashgan?"
            % (marta, otib))


def ortacha_tezlik(qism: str, v1: str, v2: str) -> str:
    return (r"Mashinaning tezligi yo'lning %s qismida %s km/soat, "
            r"qolgan qismida esa %s km/soat bo'lgan bo'lsa, uning "
            r"harakat davomidagi o'rtacha tezligini toping."
            % (qism, v1, v2))


def testlar(ali: str, vali: str, minut: str) -> str:
    return (r"Ali bir soatda %sta, Vali esa %s ta test yecha oladi. "
            r"Test topshiriqlarini to'liq bajarish uchun Vali Aliga "
            r"qaraganda %s minut kam vaqt sarfladi. Test "
            r"topshiriqlari nechta testdan iborat bo'lgan?"
            % (ali, vali, minut))


# ── 209-bet, 1--7 ────────────────────────────────────────────
MASALALAR: list[str] = [
    poyezd("Buxoro", "600", "4"),
    poyezd("Samarqand", "270", "2"),
    poyezd("Qarshi", "440", "4"),
    gildirak(r"1{,}5", "21", "231"),
    gildirak(r"2{,}1", "16", "462"),
    gildirak(r"1{,}2", "32", "348"),
    quruvchi(r"7{,}5", r"1{,}3", r"1{,}8"),
]

# ── 210-bet, 8--14 ───────────────────────────────────────────
MASALALAR += [
    quruvchi(r"6{,}2", r"2{,}4", r"2{,}1"),
    quruvchi(r"8{,}2", r"4{,}3", r"7{,}2"),
    yaqinlashish("60", "70"),
    yaqinlashish("85", "75"),
    yaqinlashish("73", "72"),
    uchrashuv_vaqti("270", "70", "110"),
    uchrashuv_vaqti("350", "60", "80"),
]

# ── 211-bet, 15--20 ──────────────────────────────────────────
MASALALAR += [
    uchrashuv_vaqti("540", "100", "80"),
    ikkinchi_tezlik("600", "4", "70"),
    ikkinchi_tezlik("400", "2", "110"),
    ikkinchi_tezlik("900", "5", "80"),
    uchrashuv_joyi("640", "70", "90"),
    uchrashuv_joyi("720", "80", "100"),
]

# ── 212-bet, 21--27 ──────────────────────────────────────────
MASALALAR += [
    uchrashuv_joyi("900", "85", "95"),
    kechikkan("900", "100", "3", "50"),
    kechikkan("1000", "100", "2", "60"),
    kechikkan("600", "80", "4", "60"),
    velosipedchilar("18", "15", "3"),
    velosipedchilar("16", "20", "4"),
    velosipedchilar("20", "24", "2"),
]

# ── 213-bet, 28--33 ──────────────────────────────────────────
MASALALAR += [
    quvib("60", "3", "90"),
    quvib("70", "3", "80"),
    quvib("50", "3", "75"),
    yetib_oldi(r"10{,}2", "1", "3"),
    yetib_oldi(r"13{,}4", "2", "4"),
    yetib_oldi(r"14{,}5", "2", "5"),
]

# ── 214-bet, 34--39 ──────────────────────────────────────────
MASALALAR += [
    halqa("10", "90", "70", "birinchi avtomobil ikkinchi "
          "avtomobilni", "1"),
    halqa("20", "100", "90", "birinchi avtomobil ikkinchi "
          "avtomobilni", "1"),
    halqa("15", "80", "85", "ikkinchi avtomobil birinchi "
          "avtomobilni", "2"),
    teploxod(r"24{,}2", r"6{,}2", "126"),
    teploxod(r"13{,}2", r"4{,}2", "144"),
    teploxod(r"19{,}8", r"2{,}8", "187"),
]

# ── 215-bet, 40--45 ──────────────────────────────────────────
MASALALAR += [
    vertolyot("3", "4", "12"),
    vertolyot(r"2{,}5", "3", "10"),
    vertolyot("4", r"4{,}5", "15"),
    qayiq("72", "7", "3"),
    qayiq("80", "12", "5"),
    qayiq("60", "9", r"1{,}5"),
]

# ── 216-bet, 46--51 ──────────────────────────────────────────
MASALALAR += [
    usta_qolgan("18", "24", "5"),
    usta_qolgan("12", "24", "3"),
    usta_qolgan("16", "24", "4"),
    usta_birga("12", "18"),
    usta_birga("24", "30"),
    usta_birga("18", "36"),
]

# ── 217-bet, 52--57 ──────────────────────────────────────────
MASALALAR += [
    ali_vali_ish("9", "12"),
    ali_vali_ish("12", "18"),
    ali_vali_ish("18", "54"),
    ustalar("18", "6"),
    ustalar("15", "3"),
    ustalar("20", "8"),
]

# ── 218-bet, 58--63 ──────────────────────────────────────────
MASALALAR += [
    quvurlar("9", "12"),
    quvurlar("12", "15"),
    quvurlar("8", "10"),
    quvur_farq("9", "24"),
    quvur_farq("8", "12"),
    quvur_farq("18", "15"),
]

# ── 219-bet, 64--69 ──────────────────────────────────────────
MASALALAR += [
    qotishma("40", "18"),
    qotishma("30", "35"),
    qotishma("70", "24"),
    suv_qoshildi("25", "400", "100"),
    suv_qoshildi("20", "500", "300"),
    suv_qoshildi("50", "100", "60"),
]

# ── 220-bet, 70--75 ──────────────────────────────────────────
MASALALAR += [
    ikki_eritma("100", "15", "300", "40"),
    ikki_eritma("300", "20", "100", "40"),
    ikki_eritma("600", "15", "100", "10"),
    sut("5", "30", "8", "6"),
    sut("4", "50", "10", r"6{,}25"),
    sut("3", "60", "7", "6"),
]

# ── 221-bet, 76--81 ──────────────────────────────────────────
MASALALAR += [
    meva("800", "80", "50"),
    meva("100", "65", "30"),
    meva("600", "85", "60"),
    tokildi("100", "40", "50"),
    tokildi("200", "30", "10"),
    tokildi("400", "10", "20"),
]

# ── 222-bet, 82--87 ──────────────────────────────────────────
MASALALAR += [
    tokildi2("600", "30", "50", "50"),
    tokildi2("400", "20", "50", "50"),
    tokildi2("500", "20", "40", "30"),
    suv_qosh("40", "20", "10"),
    suv_qosh("50", "30", "20"),
    suv_qosh("80", "15", "12"),
]

# ── 223-bet, 88--93 ──────────────────────────────────────────
MASALALAR += [
    buglat("40", "10", "20"),
    buglat("60", "20", "30"),
    buglat("80", "15", "25"),
    uchovi("12", "15", "20"),
    uchovi("9", "12", "18"),
    marta_katta_tezlik(r"1{,}5", "bir soat"),
]

# ── 224-bet, 94--99 ──────────────────────────────────────────
MASALALAR += [
    marta_katta_tezlik("2", "ikki soat"),
    marta_katta_tezlik(r"1{,}2", "uch soat"),
    ortacha_tezlik("uchdan bir", "60", "90"),
    ortacha_tezlik("uchdan bir", "80", "100"),
    ortacha_tezlik("to'rtdan bir", "60", "80"),
    testlar("15", "16", "9"),
]

# ── 225-bet, 100--101 ────────────────────────────────────────
MASALALAR += [
    testlar("20", "21", "3"),
    testlar("24", "25", "1"),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    list(range(1, 10)) + list(range(13, 25))
    + list(range(28, 46)) + list(range(46, 64))
    + list(range(64, 91)) + list(range(91, 102)))}


# Kitobning 225--226-betidagi javoblar bo'limi (101/101).
KALIT = [
    r"150 km/soat", r"135 km/soat", r"110 km/soat",
    r"$31{,}5$ m; 154 marta", r"$33{,}6$ m; 220 marta",
    r"$38{,}4$ m; 290 marta", r"$18{,}1$ km", r"$16{,}9$ km",
    r"$27{,}9$ km", r"130 km/soat",
    r"160 km/soat", r"145 km/soat", r"$1{,}5$ soat",
    r"$2{,}5$ soat", r"3 soat",
    r"80 km/soat", r"90 km/soat", r"100 km/soat", r"280 km",
    r"320 km",
    r"425 km", r"200 km", r"300 km", r"120 km", r"9 km",
    r"16 km", r"8 km", r"6 soat", r"21 soat", r"6 soat",
    r"$13{,}6$ km/soat", r"$20{,}1$ km/soat", r"$20{,}3$ km/soat",
    r"$0{,}5$ soat", r"2 soat",
    r"6 soat", r"7 soat", r"16 soat", r"11 soat", r"288 km",
    r"300 km", r"1080 km", r"21 km/soat", r"15 km/soat",
    r"$13{,}5$ km/soat",
    r"$\tfrac{37}{72}$", r"$\tfrac58$", r"$\tfrac7{12}$",
    r"$7{,}2$ kun", r"$13\tfrac13$ kun",
    r"12 kun", r"36 kun", r"36 kun", r"27 kun", r"6 kun",
    r"6 kun", r"6 kun", r"36 soat", r"60 soat", r"40 soat",
    r"$36;12$", r"$24;12$", r"$45;30$", r"30 g", r"50 g",
    r"80 g", r"$20\%$", r"$12{,}5\%$", r"$31{,}25\%$",
    r"$33{,}75\%$",
    r"$25\%$", r"$\tfrac{100}7\%$", r"15 litr", r"30 litr",
    r"180 litr",
    r"320 kg", r"50 kg", r"225 kg", r"$20\%$", r"$27\%$",
    r"$8\%$", r"$7{,}5\%$", r"$5\%$", r"$8{,}4\%$", r"40 g",
    r"25 g", r"20 g", r"20 g", r"20 g", r"32 g",
    r"10 kun", r"8 kun", r"$1{,}2$ soat", r"$1\tfrac13$ soat",
    r"$8\tfrac2{11}$",
    r"$\tfrac{540}7$", r"$\tfrac{1200}{13}$", r"$\tfrac{960}{13}$",
    r"36 ta", r"21 ta",
    r"10 ta",
]


BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 15-MAVZU
%%  "Matnli masalalar (2-qism)"
%%  (209-225-betlar, 101 masala, chizma yo'q)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob15_asl.py
%%
%%  91--101-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%  Qo'llanmada bu mavzu 15a/15b/15c hujjatlariga bo'linadi.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_15-mavzu_asl.tex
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
  15.\ MATNLI MASALALAR (2-QISM)}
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
