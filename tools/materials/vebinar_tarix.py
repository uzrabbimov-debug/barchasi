# -*- coding: utf-8 -*-
"""Tarix vebinari misollari — 20 ta.

MANBA: loyiha papkasidagi Milliy sertifikat test to'plamlari

    mavzularboyicha/tarix/Milliy sertifikat testlari/
        TMS.11-MART JAVOBLARI(@tarixtestmaster).pdf
        TMS.MART-5.(@tarixtestmaster) TAHLIL JAVOBI.pdf
        TMS.MART-6.(@tarixtestmaster) TAHLIL.pdf
        TMS.MART-8.2026.(@tarixtestmaster).pdf

Savol, to'rt variant va to'g'ri javob PDF ichidan dastur bilan
ko'chirildi: to'g'ri javob PDF hujjatidagi Highlight izohi bilan
belgilangan, ya'ni javob taxmin qilinmagan — manbadagi belgidan
o'qilgan. Ajratuvchi skript: `brand/vebinar/_tarix_manba/ajrat2.py`.

Faqat mustaqil savollar olindi — jadval, xarita, chizma yoki
Eyler-Venn diagrammasiga tayanadiganlari tashlab yuborildi, chunki
ular slaydda rasm talab qiladi.

Savol o'rinlari rasmiy spetsifikatsiya bo'yicha (`Tarix-spets.pdf`):

     1-20   Siyosiy tarix (yopiq)
    21-26   Ijtimoiy-iqtisodiy tarix (yopiq)
    27-32   Madaniy tarix (yopiq)
    33-35   Moslashtirish
    36-44   Ochiq — siyosiy tarix
    45      Ochiq — ijtimoiy-iqtisodiy tarix

Bo'limlar: I Qadimgi davr · II O'rta asrlar · III Yangi davr ·
IV Eng yangi davr.

Qiyinlik: 4 oson · 10 o'rta · 6 qiyin.

    (mavzu, daraja, bo'lim, savol_o'rni, savol, [A, B, C, D],
     to'g'ri harf, notiq izohi)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika import matn                # noqa: E402

SAVOLLAR = [
    ("Qadimgi janglar", "oson", "Qadimgi davr", "1-savol",
     "Quyidagi janglardan qaysi biri qadimgi dunyo tarixida yuz "
     "bermagan?",
     ["Austerlis jangi", "Nineviya jangi",
      "Marafon jangi", "Zama jangi"], "A",
     "Uchtasi qadimgi davr, bittasi 1805-yil. Sanani bilmasa ham "
     "«Austerlis» nomi qadimgi dunyoga o'xshamasligini sezish "
     "kerak — nomning o'zi Yevropa, qadimgi Sharq emas."),

    ("Qadimgi janglar", "oson", "Qadimgi davr", "2-savol",
     "Quyidagi janglardan qaysi biri qadimgi dunyo tarixida "
     "bo'lmagan?",
     ["Kadesh jangi", "Gavgamela jangi",
      "Talas jangi", "Salamin jangi"], "C",
     "Talas — 751-yil, o'rta asrlar. Qolgan uchtasi eramizdan "
     "avvalgi davr. Ikkita savol ketma-ket bir xil qolipda kelgani "
     "diqqat bilan o'qishni talab qiladi: birida «yuz bermagan», "
     "birida «bo'lmagan»."),

    ("Yevropa sulolalari", "o'rta", "O'rta asrlar", "3-savol",
     "Yuz yillik urush boshlangan vaqtda Fransiyada qaysi sulola "
     "hukmronlik qilayotgan edi?",
     ["Karolinglar", "Kapetinglar",
      "Valualar", "Burbonlar"], "C",
     "Urush 1337-yilda boshlangan. Kapetinglar 1328-yilda "
     "tugagan — atigi to'qqiz yil oldin. Ana shu yaqin sana "
     "chalg'ituvchi variantni kuchli qiladi."),

    ("Slavyanlar", "qiyin", "O'rta asrlar", "4-savol",
     "Nuqtalar o'rniga mantiqan mos keluvchi javobni toping. "
     "VI–IX asrlarda g'arbiy slavyanlar: polyaklar, chexlar, …",
     ["Serblar, severyanlar", "Pomorlar, antlar",
      "Xorvatlar, dregovichlar", "Bodrichlar, lyutichlar"], "D",
     "Savol «g'arbiy» so'ziga qurilgan. Serblar va xorvatlar — "
     "janubiy, dregovichlar va severyanlar — sharqiy slavyanlar. "
     "Bitta so'zga e'tibor bermaslik — tayyor xato."),

    ("Vizantiya va slavyanlar", "o'rta", "O'rta asrlar", "5-savol",
     "Buyuk Moraviya knyazi nima maqsadda Vizantiyadan din bo'yicha "
     "ustozlar yuborishni so'raydi?",
     ["Vizantiya hukmdoriga xayrixohlik bildirish maqsadida",
      "Nemis ruhoniylarining ta'siridan qutulish maqsadida",
      "Mamlakat aholisini birlashtirish maqsadida",
      "Yirik saltanat barpo etish maqsadida"], "B",
     "Sabab–natija savoli. Kirill va Mefodiy aynan shu iltimosdan "
     "keyin yuborilgan. Mustaqillikni saqlash — siyosiy sabab, "
     "din esa vosita. Shuni tushuntirsangiz sana yodlanmaydi, "
     "o'z-o'zidan esda qoladi."),

    ("Arab xalifaligi", "o'rta", "O'rta asrlar", "6-savol",
     "Tarixiy shaxsni aniqlang. Xitoy va arab tilidagi solnomalarga "
     "ko'ra, g'ayratli va uddaburon lashkarboshi, adolatli hukmdor, "
     "xiyonatni yoqtirmaydigan, o'jar tabiatli, ilmli va "
     "she'riyatni qadrlovchi inson sifatida gavdalangan.",
     ["Abu Muslim", "Ubaydulloh ibn Ziyod",
      "Qutayba ibn Muslim", "Ziyod ibn Solih"], "C",
     "To'rtala nom ham Movarounnahr bilan bog'liq — shuning uchun "
     "qiyin. Kalit: «Xitoy solnomalari» — Qutayba Xitoy "
     "chegarasigacha yurish qilgan sarkarda."),

    ("Eron tarixi", "o'rta", "Yangi davr", "7-savol",
     "Quyidagi qaysi tarixiy shaxs XVIII asrning 30-yillari oxiri – "
     "40-yillari boshida Eronda hukmronlik qilgan?",
     ["Sulton Husayn", "Taxmasp II",
      "Og'a Muhammad", "Nodirshoh"], "D",
     "To'rttasi ham XVIII asr Eroni. Faqat o'nyillik ajratadi: "
     "Nodirshoh 1736–1747. Og'a Muhammad — asr oxiri, qojarlar. "
     "Bu — «bir asr ichida adashtirish» turkumi."),

    ("Xonliklar", "o'rta", "Yangi davr", "8-savol",
     "Quyidagilardan XVIII asrning ikkinchi yarmida bo'lib o'tgan "
     "voqeani belgilang.",
     ["Xivada Elbarsxon hukmronligi boshlandi",
      "Xiva xonligida qo'ng'irotlar sulolasi hukmronligi rasman "
      "o'rnatildi",
      "Muhammad Aminxon madrasasining qurilishi boshlandi",
      "Qo'qonda Olimbek hukmronligi boshlandi"], "D",
     "Barcha variant — xonliklar tarixidan, faqat davri boshqa. "
     "Doskada uchta xonlikning vaqt chizig'ini chizing: sanani "
     "emas, o'rnini eslab qolishadi."),

    ("XIX asr O'rta Osiyo", "qiyin", "Yangi davr", "9-savol",
     "Quyida keltirilgan ma'lumotlardan qaysi biri XIX asr O'rta "
     "Osiyo davlatlari tarixi uchun xos emas?",
     ["Qoraqalpoqlar Xiva xonligiga to'la bo'ysundirildi",
      "Qo'qon xonligida Olimxon hukmronligi boshlandi",
      "Xiva xonligida Oliy Kengash ta'sis etildi",
      "Buxoro amirligida Dinnosirbek boshchiligida Marv aholisi "
      "qo'zg'olon ko'tardi"], "B",
     "«Xos emas» — inkor savol. Uchtasi XIX asr, bittasi XVIII asr "
     "oxiri. Inkor savolda birinchi to'g'ri variantni belgilab "
     "qo'yish — imtihonda eng ko'p yo'qotiladigan ball."),

    ("Turkiston", "o'rta", "Yangi davr", "10-savol",
     "Andijon qo'zg'oloni tufayli podsho Nikolay II tomonidan "
     "lavozimidan chetlatilgan Turkiston general-gubernatori kim "
     "edi?",
     ["Kaufman", "Vrevskiy", "Korolkov", "Duxovskiy"], "B",
     "Kaufman — birinchi general-gubernator, eng mashhur nom, "
     "shuning uchun qo'l o'ziga tortadi. Duxovskiy esa Vrevskiydan "
     "keyin kelgan. Ketma-ketlikni bilish shart."),

    ("Xiva xonligi", "qiyin", "Yangi davr", "11-savol",
     "1912-yilda Hazorasp va Xonqada ko'tarilgan xalq norozilik "
     "chiqishlari qanday yangi omilni namoyon qildi?",
     ["Qo'zg'olonchilar o'qotar aslahalar bilan qurollanib, urush "
      "olib borish taktikasini o'zlashtirgan edilar",
      "Qo'zg'olonchilar bir qator siyosiy talablar bilan chiqdilar",
      "Qo'zg'olonchilar safida yirik yer egalarining vakillari ham "
      "bor edi",
      "Qo'zg'olonchilar rus dehqonlari bilan ittifoqlikda "
      "harakatlanganlar"], "A",
     "Savol «yangi omil» deb so'rayapti — ya'ni oldingi "
     "qo'zg'olonlarda bo'lmagan narsa. Har bir variant o'zicha "
     "to'g'riday tuyuladi; farqni aynan «yangilik» so'zi "
     "belgilaydi."),

    ("Afg'oniston", "qiyin", "Yangi davr", "12-savol",
     "Tarixiy shaxsni aniqlang. O'z raqiblaridan qochib 11 yil "
     "davomida Samarqand va Toshkentda surgunda yashagan. Turkiston "
     "general-gubernatori K.P.Kaufman uni iliq kutib olgan. "
     "1893-yilda Britaniya Hindistoni tashqi ishlar kotibi Mortimer "
     "Dyurand bilan chegara shartnomasi imzolagan.",
     ["Ayubxon", "Sheralixon",
      "Abdurahmonxon", "Habibullaxon"], "C",
     "Kalit — Dyurand chizig'i, 1893. Habibullaxon uning o'g'li, "
     "keyingi avlod. Ikki avlodni aralashtirish — bu turkumdagi "
     "asosiy tuzoq."),

    ("Birinchi jahon urushi", "o'rta", "Eng yangi davr", "13-savol",
     "Birinchi jahon urushida qaysi davlatning maqsadi urushda "
     "kimning qo'li baland kelishiga amalda ishonch hosil qilish "
     "hamda qaysi tomon urushdan so'ng ko'p o'lja va'da qilishiga "
     "qarab harakat qilish edi?",
     ["Bolgariya", "Polsha", "Italiya", "AQSh"], "C",
     "Italiya Uchlar ittifoqi a'zosi bo'la turib, 1915-yilda "
     "Antanta tomoniga o'tgan. «O'lja va'dasi» — London bitimi. "
     "Bu savol yodlashni emas, motivni tushunishni tekshiradi."),

    ("Yevropa integratsiyasi", "o'rta", "Eng yangi davr", "14-savol",
     "Fransiyaning qaysi prezidenti Germaniya bilan yaqinlashish va "
     "G'arbiy Yevropa mamlakatlarining birlashishini o'zining asosiy "
     "vazifasi deb bildi?",
     ["J.Shirak", "F.Mitteran", "F.Olland", "Sh.de Goll"], "B",
     "De Goll — aksincha, mustaqil siyosat tarafdori edi. Eng "
     "mashhur nom har doim ham to'g'ri javob emas — buni "
     "o'quvchilarga alohida uqtiring."),

    ("Mustaqillik davri", "oson", "Eng yangi davr", "15-savol",
     "Quyidagilardan qaysi biri O'zbekiston Respublikasi birinchi "
     "Prezidenti Islom Karimov davrida sodir bo'lgan?",
     ["Angren–Pop temir yo'li va Qamchiq tunneli ochildi",
      "Toshkent metropolitenining Sergeli liniyasi qurilishi "
      "boshlandi",
      "Yuridik va jismoniy shaxslar xorijiy valyutani hech qanday "
      "cheklovlarsiz almashtirish imkoniga ega bo'ldi",
      "Toshkentdagi «Bobur» bog'iga «Do'stlik» bog'i nomi "
      "berildi"], "A",
     "2016-yil iyun — Qamchiq tunneli ochilgan. Valyuta erkinligi "
     "2017-yil sentabr, ya'ni keyingi davr. Bir yil farq qiladi, "
     "shuning uchun aniq sana kerak."),

    ("O'rta asr savdosi", "o'rta", "O'rta asrlar", "21-savol",
     "Quyidagilardan «Ko'hna qit'a»ning katta qismini birlashtirgan "
     "dastlabki Yevropa ittifoqini aniqlang.",
     ["«Ost-Indiya» kompaniyasi", "Reyn savdo va sanoat ittifoqi",
      "Ganza ittifoqi", "Shvabiya ittifoqi"], "C",
     "Ijtimoiy-iqtisodiy bo'lim savoli. Ganza — XIII asrdan "
     "boshlangan shaharlar ittifoqi. «Ost-Indiya» — mustamlaka "
     "kompaniyasi, ittifoq emas: atamalarni farqlash kerak."),

    ("Turkiston iqtisodi", "qiyin", "Yangi davr", "22-savol",
     "Turkistonda paxtaga o'zgarmas davlat narxlari joriy etilgan "
     "vaqtda general-gubernator kim edi?",
     ["K.P.fon Kaufman", "F.Martson",
      "A.Vrevskiy", "A.Kuropatkin"], "B",
     "Yana general-gubernatorlar ketma-ketligi, lekin bu safar "
     "iqtisodiy voqea bilan. Bir jadvalni yodda saqlash ikki-uch "
     "savolni yechadi — buni ta'kidlang."),

    ("Temuriylargacha ilm", "o'rta", "O'rta asrlar", "27-savol",
     "Mahmud G'aznaviy qaysi olimni o'z saroyiga keltirish uchun "
     "uning siymosini qog'ozga ko'chirtirib, qanday bo'lmasin "
     "topishga farmon bergan edi?",
     ["Abu Rayhon Beruniy", "Abu Sahl Masihiy",
      "Abulqosim Firdavsiy", "Abu Ali ibn Sino"], "D",
     "Beruniy G'aznaviy saroyida bo'lgan — shuning uchun u kuchli "
     "chalg'ituvchi. Lekin qidirilgan, qochgan olim Ibn Sino. "
     "«Qochgan» so'ziga urg'u bering."),

    ("Qadimgi qal'alar", "qiyin", "Qadimgi davr", "28-savol",
     "Quyidagi qaysi qal'a toshdan qurilgan mudofaa devorlari bilan "
     "o'ralgan?",
     ["Kampirtepa qal'asi", "Uzundara qal'asi",
      "Oyxonim qal'asi", "Tuproqqal'a qal'asi"], "B",
     "O'rta Osiyoda deyarli hamma qal'a paxsa va xom g'ishtdan. "
     "Tosh devor — istisno, shuning uchun savol shunga qurilgan. "
     "Tuproqqal'a nomining o'zi javobni inkor qiladi."),

    ("Qadimgi Rim madaniyati", "oson", "Qadimgi davr", "29-savol",
     "Qadimgi Rimda shisha yoki tosh parchalaridan ishlangan "
     "suratlar qanday nomlangan?",
     ["freska", "forum", "akveduk", "mozaika"], "D",
     "Freska — nam suvoqqa bo'yoq bilan, mozaika — parchalardan. "
     "Forum va akveduk umuman surat emas. Madaniy tarix bo'limida "
     "atamalarni aniq farqlash — ballning yarmi."),
]


def olcha() -> list[dict]:
    """Boshqa fanlardagi bilan bir xil tuzilishdagi ro'yxat."""
    ogirlik = {"oson": 0, "o'rta": 1, "qiyin": 2}
    tartib = sorted(SAVOLLAR, key=lambda s: (ogirlik.get(s[1], 9),
                                             int(s[3].split("-")[0])))
    natija = []
    for k, (mavzu, daraja, bolim, orin, sav, var, togri, izoh) in \
            enumerate(tartib):
        i = "ABCD".index(togri)
        natija.append(dict(
            qid=1000 + k, tid=0, mavzu=mavzu, daraja=daraja,
            orin=orin, orinlar=[int(orin.split("-")[0])],
            chastota="", usul=bolim,
            vaqt="%02d:00" % (4 + round(k * 3.4)),
            sav=matn(sav), var=[matn(v) for v in var],
            togri=i, javob=matn(var[i]),
            qadamlar=[], izoh=izoh,
            sav_tex=sav, var_tex=list(var),
            qadam_tex=[], javob_tex=var[i],
        ))
    return natija


if __name__ == "__main__":
    import re
    for k, m in enumerate(olcha(), 1):
        print("%2d %-6s %-9s %-24s -> %s" % (
            k, m["daraja"], m["orin"], m["mavzu"][:24],
            re.sub("<[^>]+>", "", m["javob"])[:40]))
