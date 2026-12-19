# -*- coding: utf-8 -*-
"""Darslik § → rasmiy MS taksonomiya (spec01.pdf) kichik mavzusi — metodist crosswalk'i.

Har qator: § raqami → bitta kichik mavzu yoki «|» bilan nomzodlar to'plami + qoida.
Bu savol MAZMUNI emas, faqat joylashuv (qaysi paragrafdan olingani) bo'yicha bog'lash.
Crosswalk ekspert tomonidan bir marta ko'rib chiqiladi (≈520 qator, 2451 savol o'rniga).

Statuslar (map_question):
  EXACT_SOURCE_MAPPING   — § sarlavhasi va kichik mavzu nomida bir xil belgilovchi atama bor
                           VA (nazariya birligi bet oralig'i bor bo'lsa) u ham shu mavzuni beradi.
  STRONG_SOURCE_MAPPING  — § crosswalk'i yagona mavzu beradi (metodist qoidasi) yoki nazariya birligi,
                           yoki nomzodlar ichidan savol matnidagi belgilovchi atama bittasini tanlaydi.
  MAPPING_PENDING        — bir nechta nomzod qoldi / manbalar zid.
  NO_MAPPING             — dalil yo'q.
"""
from __future__ import annotations

import re

# ------------------------------------------------------------------ qoidalar (qisqa izoh)
R_ORG_BOT = "o'simlik organlari/jarayonlari → B04.M01.Q02 (spec: tuzilishi, vegetativ+generativ organlari, hayotiy jarayonlari, ko'payishi)"
R_SPORE = "suvo'tlar, yo'sin, qirqbo'g'im, qirqquloq, ochiq urug'lilar → B04.M01.Q03 (Sporali va ochiq urug'li)"
R_FAM = "yopiq urug'lilar oilalari → B04.M02.Q04 (Magnoliyasimon va lolasimonlarga mansub oilalar)"
R_TIP = "umurtqasizlar tipi § nomida → spec'dagi aynan shu tip kichik mavzusi"
R_VERT_STR = "umurtqali sinf vakilining tuzilishi/ko'payishi/ahamiyati → B04.M04.Q03"
R_VERT_DIV = "umurtqali sinf/turkum xilma-xilligi, sistematik guruhlar → B04.M04.Q02 (Asosiy sinflarining tavsifi)"
R_ENDO = "endokrin bezlar: spec B05.M01 da alohida kichik mavzu yo'q → Q02 (organlar sistemasining tuzilishi va vazifalari)"
R_TITLE = "§ sarlavhasi kichik mavzu nomi bilan mos"
R_LAB = "laboratoriya/amaliy mashg'ulot — oldingi § mavzusi nomzod, aniq emas"

X = {
    "drs06a": {
        1: ("B04.M01.Q01", "botanika — o'simliklar dunyosi haqidagi fan"),
        2: ("B04.M01.Q02", R_ORG_BOT), 3: ("B04.M02.Q01", "hayotiy shakllar — o'simliklar xilma-xilligi"),
        4: ("B02.M01.Q07", "o'simlik hujayrasi tuzilishi → hujayraviy tuzilish qiyosi"),
        5: ("B02.M01.Q05|B02.M01.Q07", "hujayra hayotiy faoliyati — aniq kichik mavzu yo'q"),
        6: ("B04.M01.Q02", "to'qimalar — spec nomida «to'qimalari»"),
        **{i: ("B04.M01.Q02", R_ORG_BOT) for i in range(7, 37)},
        33: ("B02.M04.Q06|B04.M01.Q02", "gulli o'simliklarda urug'lanish — B02.M04.Q06 nomida aynan shu"),
        37: ("B07.M01.Q08|B07.M01.Q09", "o'simliklarga ekologik omillar ta'siri"),
        38: ("B03.M01.Q02", "sistematika — taksonomik birliklar"),
        **{i: ("B04.M01.Q03", R_SPORE) for i in range(39, 46)},
        46: ("B04.M02.Q03", "yopiq urug'lilar umumiy tavsifi"),
        **{i: ("B04.M02.Q04", R_FAM) for i in range(47, 59)},
        59: ("B07.M04.Q01", "yerda o'simliklar dunyosining rivojlanishi → o'simliklar filogenezi"),
    },
    "drs07a": {
        1: ("B04.M03.Q01", "zoologiya — hayvonot dunyosi"),
        2: ("B04.M03.Q02|B03.M01.Q02", "hayvon organizmi tuzilishi va klassifikatsiyasi"),
        **{i: ("B04.M03.Q05", R_TIP) for i in (3, 4, 5)},
        **{i: ("B04.M03.Q06", R_TIP) for i in (6, 7)},
        **{i: ("B04.M03.Q07", R_TIP) for i in (8, 9)},
        10: ("B04.M03.Q08", R_TIP), 11: ("B04.M03.Q07|B04.M03.Q08", "parazit chuvalchanglar — yassi va to'garak"),
        12: ("B04.M03.Q08", R_TIP), 13: ("B04.M03.Q08", R_TIP),
        14: ("B04.M03.Q09", R_TIP), 15: ("B04.M03.Q09", R_TIP),
        **{i: ("B04.M03.Q10", R_TIP + " (qisqichbaqasimonlar, o'rgimchaksimonlar, hasharotlar)") for i in range(16, 28)},
        28: ("B04.M04.Q01", "lansetnik — xordalilar tipi"),
        **{i: ("B04.M04.Q03", R_VERT_STR) for i in (29, 30, 31, 32, 35, 36, 37, 38, 41, 42, 43, 44, 45, 49, 50, 51, 52, 58, 59)},
        **{i: ("B04.M04.Q02", R_VERT_DIV) for i in (33, 34, 39, 40, 46, 47, 48, 53, 54, 55, 56, 57)},
    },
    "drs08a": {
        1: ("B05.M01.Q02|B05.M01.Q08", "kirish: odam anatomiyasi, fiziologiyasi, gigiyenasi"),
        2: ("B02.M01.Q07", "odam (hayvon) hujayrasi tuzilishi"), 3: ("B02.M01.Q05|B05.M01.Q01", "hujayra va organizm hayotiy xossalari"),
        4: ("B05.M01.Q01|B05.M01.Q02", "to'qimalar, organlar"),
        **{i: ("B05.M01.Q02", R_ENDO) for i in (5, 6, 7, 8)},
        **{i: ("B05.M01.Q03", "tayanch-harakatlanish sistemasi") for i in (9, 10, 11, 12, 13)},
        **{i: ("B05.M01.Q04", "qon — organizmning ichki muhiti") for i in (14, 15, 16)},
        17: ("B05.M01.Q04|B05.M01.Q05|B05.M01.Q06|B05.M01.Q07", "leykotsitlar: immunitet/qon guruhi/qon quyish shu §da"),
        **{i: ("B05.M01.Q03", "qon aylanish sistemasi") for i in (18, 19, 20, 21, 22)},
        **{i: ("B05.M02.Q03", "nafas olish organlari") for i in (23, 24, 25)},
        **{i: ("B05.M02.Q03", "ovqat hazm qilish organlari") for i in (26, 27, 28)},
        29: ("B05.M02.Q06|B05.M02.Q05|B05.M02.Q03", "oshqozon-ichak kasalliklari va ularning oldini olish"),
        30: ("B05.M02.Q01", R_TITLE), 31: ("B05.M02.Q01", R_TITLE), 32: ("B05.M02.Q02", R_TITLE),
        33: ("B05.M02.Q01", "energiya sarfi — modda va energiya almashinuvi"),
        **{i: ("B05.M02.Q04", "teri tuzilishi va gigiyenasi") for i in (34, 35, 36)},
        37: ("B05.M02.Q03", "siydik ajratish (ayirish) organlari"), 38: ("B05.M02.Q03", "siydik ajratish (ayirish) organlari"),
        **{i: ("B05.M03.Q01", "nerv sistemasi") for i in (39, 40, 41, 42, 43, 44)},
        45: ("B05.M03.Q04", R_TITLE), 46: ("B05.M03.Q04", "shartli reflekslar — oliy nerv faoliyati"),
        47: ("B05.M03.Q07", R_TITLE), 48: ("B05.M03.Q07", "hissiyot"), 49: ("B05.M03.Q07", "xotira"),
        50: ("B05.M03.Q06", R_TITLE), 51: ("B05.M03.Q04|B05.M03.Q01", "nerv faoliyati tiplari, gigiyenasi"),
        **{i: ("B05.M03.Q03", "sezgi organlari (analizatorlar)") for i in range(52, 58)},
        **{i: ("B05.M03.Q08", "ko'payish, homila, bola rivojlanishi → reproduktiv salomatlik") for i in (58, 59, 60)},
        61: ("", "odamning biologik va ijtimoiy tabiati — spec'da mos kichik mavzu yo'q"),
    },
    "drs08b": {
        1: ("B05.M01.Q02|B05.M01.Q08", "kirish: salomatlik, anatomiya, fiziologiya, gigiyena"),
        2: ("B02.M01.Q07", "odam (hayvon) hujayrasi tuzilishi"), 3: ("B05.M01.Q01|B05.M01.Q02", "to'qimalar, organlar, organlar sistemasi"),
        4: ("B05.M02.Q08", "organizm va tashqi muhit (Orol fojiasi, magnit bo'ronlari)"),
        **{i: ("B05.M01.Q03", "tayanch-harakatlanish sistemasi") for i in range(5, 11)},
        11: ("B05.M01.Q04", R_TITLE), 12: ("B05.M01.Q04", "qon tarkibi — ichki muhit"),
        13: ("B05.M01.Q05|B05.M01.Q06", "qon guruhlari (qon quyish ham shu §da)"), 14: ("B05.M01.Q07", R_TITLE),
        **{i: ("B05.M01.Q03", "qon aylanish sistemasi") for i in (15, 16, 17)},
        18: ("B05.M02.Q08", "tashqi muhit omillarining yurak-qon tomir sistemasiga ta'siri"),
        **{i: ("B05.M02.Q03", "nafas olish organlari") for i in (19, 20, 21, 22)},
        **{i: ("B05.M02.Q03", "ovqat hazm qilish organlari") for i in (23, 24, 25)},
        26: ("B05.M02.Q05|B05.M02.Q06", "ovqat hazm qilish organlari gigiyenasi"),
        27: ("B05.M02.Q01", R_TITLE), 28: ("B05.M02.Q02", R_TITLE), 29: ("B05.M02.Q01", "energiya almashinuvi"),
        30: ("B05.M02.Q03", "ayirish sistemasi"),
        **{i: ("B05.M02.Q04", "teri tuzilishi va gigiyenasi") for i in (31, 32, 33)},
        **{i: ("B05.M01.Q02", R_ENDO) for i in (34, 35, 36)},
        **{i: ("B05.M03.Q01", "nerv sistemasi") for i in (37, 38, 39, 40)},
        41: ("B05.M03.Q04", R_TITLE), 42: ("B05.M03.Q05", "«Markaziy nerv sistemasining tormozlanishi» — spec nomi bilan mos"),
        43: ("B05.M03.Q04", "oliy nerv faoliyati — xulq-atvor asosi"), 44: ("B05.M03.Q07", R_TITLE),
        45: ("B05.M03.Q06", R_TITLE),
        46: ("B05.M03.Q09|B05.M03.Q01", "nerv sistemasi gigiyenasi: alkogol, giyohvandlik"),
        **{i: ("B05.M03.Q03", "sezgi organlari (analizatorlar)") for i in range(47, 52)},
        **{i: ("B05.M03.Q08", "ko'payish, homila, bola rivojlanishi → reproduktiv salomatlik") for i in (52, 53, 54)},
    },
    "drs09a": {
        1: ("B01.M01.Q01|B01.M01.Q02", "tirik organizmlarning xususiyatlari"), 2: ("B01.M01.Q02", R_TITLE),
        3: ("B01.M01.Q03", "hayotning hujayrasiz shakllari — viruslar"),
        4: ("B01.M01.Q04|B01.M01.Q05", "hayotning hujayraviy shakllari (prokariot va eukariot)"),
        5: ("B04.M01.Q01", R_TITLE), 6: ("B01.M01.Q05", "zamburug'lar — eukariot organizmlar"), 7: ("B04.M03.Q01", R_TITLE),
        8: ("", R_LAB),
        9: ("B02.M01.Q03", R_TITLE), 10: ("B02.M01.Q03", R_TITLE), 11: ("B02.M01.Q07", "prokariot hujayra — bakteriya hujayraviy tuzilishi"),
        12: ("B02.M01.Q06", "sitoplazma va organoidlar"), 13: ("B02.M01.Q06", "organoidlar"), 14: ("B02.M01.Q06", "yadro — hujayra qismi"),
        15: ("B02.M01.Q07", "o'simlik hujayrasining o'ziga xosligi"), 16: ("B02.M01.Q08", R_TITLE),
        17: ("", R_LAB), 18: ("", R_LAB),
        19: ("B02.M02.Q01", "elementar tarkib — makro va mikroelementlar"), 20: ("B02.M02.Q02", R_TITLE),
        21: ("B02.M02.Q03", R_TITLE), **{i: ("B02.M02.Q04", "organik birikmalar (oqsil, uglevod, lipid, NK)") for i in (22, 23, 24, 25, 26)},
        27: ("B02.M03.Q01", R_TITLE), 28: ("B02.M03.Q02|B02.M03.Q03", "plastik almashinuv, oqsil biosintezi"),
        29: ("B02.M03.Q04|B02.M03.Q05", "energiya almashinuvi, ATF"), 30: ("B02.M03.Q05", R_TITLE),
        31: ("B02.M03.Q07|B02.M03.Q08|B02.M03.Q09", "fotosintez"), 32: ("B02.M03.Q10|B02.M03.Q11", "xemosintez"),
        33: ("", R_LAB), 34: ("", R_LAB),
        35: ("B02.M05.Q04|B02.M05.Q03", "mitoz, hujayra sikli"), 36: ("B02.M04.Q03|B02.M04.Q01", "ko'payish xillari"),
        37: ("B02.M04.Q03|B02.M04.Q02", "jinsiy ko'payish, gametogenez"), 38: ("B02.M05.Q05", R_TITLE),
        39: ("B02.M04.Q06|B02.M04.Q07", "urug'lanish"), 40: ("B02.M04.Q04|B02.M04.Q11", "embrional rivojlanish"),
        41: ("B02.M04.Q04|B02.M04.Q11", "postembrional rivojlanish"), 42: ("B02.M04.Q13", R_TITLE),
        43: ("B02.M06.Q01|B02.M07.Q01", "irsiyat va o'zgaruvchanlik"), 44: ("B02.M06.Q02|B02.M06.Q04", "duragaylash usuli"),
        45: ("B02.M06.Q04", R_TITLE), 46: ("B02.M06.Q04", R_TITLE), 47: ("B02.M06.Q03", R_TITLE), 48: ("B02.M06.Q04", R_TITLE),
        49: ("B02.M06.Q04|B02.M06.Q15", "tahliliy chatishtirish"), 50: ("", R_LAB),
        51: ("B02.M06.Q05", R_TITLE), 52: ("B02.M06.Q06|B02.M06.Q07", R_TITLE), 53: ("B02.M06.Q08", R_TITLE), 54: ("", R_LAB),
        55: ("B02.M07.Q04|B02.M07.Q05", R_TITLE), 56: ("B02.M07.Q02|B02.M07.Q03", R_TITLE), 57: ("", R_LAB),
        58: ("B02.M06.Q11", R_TITLE), 59: ("B02.M06.Q13", R_TITLE), 60: ("B02.M08.Q03", R_TITLE),
        61: ("B02.M08.Q05|B02.M08.Q06", "hayvon va o'simlik seleksiyasi asoslari"), 62: ("B02.M08.Q06", "mikroorganizmlar seleksiyasi (shtamm)"),
        63: ("B02.M08.Q17|B02.M08.Q18", "O'zbekiston olimlarining seleksiya yutuqlari"), 64: ("", "ekskursiya"),
    },
    "drs09b": {
        1: ("B01.M01.Q01|B01.M01.Q02", "tirik organizmlarning xususiyatlari"), 2: ("B01.M01.Q02", R_TITLE),
        3: ("B01.M01.Q03", "hayotning hujayrasiz shakllari — viruslar"), 4: ("B01.M01.Q04", "prokariot hujayralar"),
        5: ("B04.M01.Q01|B01.M01.Q05", "eukariotlar — o'simliklar xilma-xilligi"), 6: ("B01.M01.Q05", "zamburug'lar"),
        7: ("B04.M03.Q01", R_TITLE), 8: ("", R_LAB),
        9: ("B02.M01.Q03", R_TITLE), 10: ("B02.M01.Q03", R_TITLE), 11: ("B02.M01.Q06|B02.M01.Q07", "eukariot hujayralar"),
        12: ("B02.M01.Q06", "sitoplazma, organoidlar"), 13: ("B02.M01.Q06", "organoidlar"), 14: ("B02.M01.Q06", "yadro"),
        15: ("B02.M01.Q07", "prokariot va eukariot hujayralar qiyosi"), 16: ("B02.M01.Q08", R_TITLE), 17: ("", R_LAB), 18: ("", R_LAB),
        19: ("B02.M02.Q01", "kimyoviy tarkib — makro va mikroelementlar"), 20: ("B02.M02.Q02", R_TITLE), 21: ("B02.M02.Q03", R_TITLE),
        **{i: ("B02.M02.Q04", "organik birikmalar (uglevod, lipid, oqsil, NK)") for i in range(22, 29)},
        29: ("", R_LAB), 30: ("B02.M03.Q01", R_TITLE), 31: ("B02.M03.Q04|B02.M03.Q05", "energiya almashinuvi"),
        32: ("B02.M03.Q05", R_TITLE), 33: ("B02.M03.Q07|B02.M03.Q08|B02.M03.Q09", "hujayraning oziqlanishi — fotosintez"),
        34: ("B02.M03.Q10|B02.M03.Q11", "xemosintez"), 35: ("B02.M03.Q02|B02.M03.Q03", "plastik almashinuv, oqsil biosintezi"),
        36: ("B02.M03.Q04", "modda va energiya almashinuvining bog'liqligi"), 37: ("", R_LAB),
        38: ("B02.M05.Q03|B02.M05.Q04", "hujayra sikli, mitoz"), 39: ("B02.M05.Q05", R_TITLE),
        40: ("B02.M04.Q03|B02.M04.Q01", "ko'payish xillari"), 41: ("B02.M04.Q03|B02.M04.Q02", "jinsiy ko'payish, gametogenez"),
        42: ("B02.M04.Q06|B02.M04.Q07", "urug'lanish"), 43: ("B02.M04.Q04|B02.M04.Q11", "embrional rivojlanish"),
        44: ("B02.M04.Q04|B02.M04.Q11", "postembrional rivojlanish"), 45: ("B02.M04.Q12", R_TITLE), 46: ("B02.M04.Q13", R_TITLE),
        47: ("B02.M06.Q01", "genetika tarixi — irsiyatning umumiy qonuniyatlari"), 48: ("B02.M06.Q04", R_TITLE),
        49: ("B02.M06.Q04|B02.M06.Q15", R_LAB), 50: ("B02.M06.Q04", R_TITLE), 51: ("B02.M06.Q15|B02.M06.Q04", "amaliy: diduragay masalalar"),
        52: ("", R_LAB), 53: ("B02.M06.Q08", R_TITLE), 54: ("B02.M06.Q08", "genlarning polimer va ko'p tomonlama ta'siri"),
        55: ("B02.M06.Q15|B02.M06.Q08", "amaliy: noallel genlar masalalari"), 56: ("B02.M06.Q05", R_TITLE),
        57: ("B02.M06.Q06|B02.M06.Q07", R_TITLE), 58: ("B02.M06.Q15|B02.M06.Q05|B02.M06.Q06", "amaliy: birikkan va jinsga bog'liq masalalar"),
        59: ("B02.M07.Q01", R_TITLE), 60: ("B02.M07.Q02|B02.M07.Q03", R_LAB + " (modifikatsion)"),
        61: ("B02.M07.Q04|B02.M07.Q05", R_TITLE), 62: ("B02.M06.Q11", R_TITLE), 63: ("B02.M06.Q13", R_TITLE),
        64: ("B02.M08.Q03", R_TITLE), 65: ("B02.M08.Q05|B02.M08.Q06", "o'simliklar va hayvonlar seleksiyasi"),
        66: ("B02.M08.Q16|B02.M08.Q17", "seleksiya va biotexnologiya"), 67: ("B02.M08.Q18|B02.M08.Q17", "O'zbekiston olimlarining yutuqlari"),
    },
    "drs10a": {
        1: ("B01.M01.Q01", R_TITLE), 2: ("B01.M01.Q02|B01.M01.Q01", "hayot mohiyati, tiriklik xususiyatlari"),
        3: ("B02.M02.Q03|B02.M02.Q01", "hayotning molekula darajasi"), 4: ("B02.M02.Q01|B02.M02.Q02", "kimyoviy tarkib"),
        5: ("B02.M02.Q04", "uglevodlar va lipidlar"), 6: ("B02.M02.Q04", "oqsillar va nuklein kislotalar"),
        7: ("B02.M01.Q05|B02.M01.Q06|B02.M01.Q02", "hayotning hujayra darajasi"),
        8: ("B02.M03.Q01|B02.M03.Q04|B02.M03.Q05", "moddalar almashinuvi"),
        9: ("B02.M03.Q02|B02.M03.Q03|B02.M03.Q07|B02.M03.Q08|B02.M03.Q09|B02.M03.Q10", "plastik almashinuv, fotosintez, xemosintez"),
        10: ("B02.M05.Q01|B02.M05.Q02", "hujayra — irsiy birlik (xromosoma)"),
        11: ("B02.M05.Q03|B02.M05.Q04|B02.M05.Q05|B02.M05.Q06", "hujayraning hayot sikli"),
        12: ("", "hayotning organizm darajasi — umumiy kirish"), 13: ("B02.M03.Q01|B02.M03.Q07|B02.M03.Q10", "oziqlanishga ko'ra turlari"),
        14: ("B02.M04.Q03|B02.M04.Q01", "jinssiz ko'payish"), 15: ("B02.M04.Q03|B02.M04.Q02|B02.M04.Q06|B02.M04.Q07", "jinsiy ko'payish"),
        16: ("B02.M04.Q08|B02.M04.Q09|B02.M04.Q10|B02.M04.Q11", "ontogenez"),
        17: ("B02.M06.Q04|B02.M06.Q01|B02.M06.Q02", "Mendel qonunlari"), 18: ("B02.M06.Q04", R_TITLE),
        19: ("B02.M06.Q05|B02.M06.Q03", "irsiyatning xromosoma nazariyasi — Morgan"), 20: ("B02.M06.Q06", R_TITLE),
        21: ("B02.M06.Q07", "jins bilan bog'liq holda irsiylanish"), 22: ("B02.M06.Q08", R_TITLE),
        23: ("B02.M07.Q01|B02.M07.Q02|B02.M07.Q03|B02.M07.Q04|B02.M07.Q05", "o'zgaruvchanlik qonuniyatlari"),
        24: ("B02.M06.Q12|B02.M06.Q11", R_TITLE), 25: ("B02.M06.Q13|B02.M06.Q14", R_TITLE),
        26: ("B02.M08.Q08", "gen muhandisligi (genetik injeneriya)"), 27: ("B02.M08.Q09", R_TITLE), 28: ("B02.M08.Q10", R_TITLE),
        29: ("B02.M08.Q11", R_TITLE), 30: ("B02.M08.Q12", R_TITLE), 31: ("B02.M08.Q13", R_TITLE),
        32: ("B02.M08.Q14|B02.M08.Q15", R_TITLE), 33: ("B02.M08.Q16", R_TITLE), 34: ("B02.M08.Q18", R_TITLE),
        35: ("B06.M01.Q01", "tur va populatsiya darajasi"), 36: ("B06.M01.Q03", R_TITLE),
        37: ("", "evolutsion g'oyalar tarixi — spec'da alohida kichik mavzu yo'q"),
        38: ("", "Linney, Lamark, Kyuve — spec'da alohida kichik mavzu yo'q"),
        39: ("B06.M02.Q01", "Darvin: evolutsiyaning harakatlantiruvchi kuchlari"),
        40: ("B06.M02.Q01", R_TITLE), 41: ("B06.M02.Q02", R_TITLE), 42: ("B06.M02.Q03", R_TITLE),
        43: ("B06.M02.Q05|B06.M01.Q02", R_TITLE), 44: ("B06.M02.Q06", R_TITLE), 45: ("B06.M02.Q08|B06.M02.Q09", R_TITLE),
        46: ("", "evolutsiya dalillari — spec'da kichik mavzu yo'q"), 47: ("", "evolutsiya dalillari — spec'da kichik mavzu yo'q"),
        48: ("", "evolutsiya dalillari — spec'da kichik mavzu yo'q"),
        49: ("B06.M03.Q01|B06.M03.Q02", "evolutsion o'zgarishlar tiplari"), 50: ("B06.M03.Q01|B06.M03.Q02", R_TITLE),
        51: ("B07.M03.Q09", "hayotning paydo bo'lishi nazariyalari → biogenez"), 52: ("B07.M03.Q09", "biokimyoviy evolutsiya → biogenez"),
        53: ("B06.M03.Q04", "eralardagi hayot — asosiy aromorfozlar"), 54: ("B06.M03.Q04", "eralardagi hayot — asosiy aromorfozlar"),
        55: ("B06.M03.Q04", "eralardagi hayot — asosiy aromorfozlar"),
        56: ("", "antropologiya — spec'da kichik mavzu yo'q"), 57: ("", "odam evolutsiyasi — spec'da yo'q"),
        58: ("", "odam evolutsiyasi — spec'da yo'q"),
    },
    "drs11a": {
        1: ("B07.M01.Q01", "ekologiya — biologik tizimlar haqidagi fan"), 2: ("B07.M01.Q01", R_TITLE),
        3: ("B07.M01.Q02|B07.M01.Q03", R_TITLE), 4: ("B07.M01.Q04", R_TITLE), 5: ("B07.M01.Q05|B07.M01.Q06", R_TITLE),
        6: ("B07.M01.Q07", R_TITLE), 7: ("B07.M01.Q08", R_TITLE),
        **{i: ("B07.M01.Q09", "yorug'lik/harorat/namlik/tuproq-topografik omillar") for i in (8, 9, 10, 11)},
        12: ("B07.M01.Q10", R_TITLE), 13: ("B07.M01.Q11", R_TITLE), 14: ("B07.M02.Q02", R_TITLE), 15: ("B07.M02.Q02", R_TITLE),
        16: ("B07.M02.Q01", "trofik struktura — ekotizim strukturasi"), 17: ("B07.M02.Q01", "mahsuldorlik"),
        18: ("B07.M02.Q03", R_TITLE), 19: ("B07.M02.Q05|B07.M02.Q07", "tabiiy ekosistemalar"), 20: ("B07.M02.Q05", R_TITLE),
        21: ("B07.M02.Q04", R_TITLE), 22: ("B07.M02.Q01|B07.M02.Q07", "biogeotsenozlar barqarorligi"), 23: ("B07.M02.Q06", R_TITLE),
        24: ("B07.M03.Q01|B07.M03.Q02", R_TITLE), 25: ("B07.M03.Q03", R_TITLE), 26: ("B07.M03.Q03", R_TITLE),
        27: ("B07.M03.Q04", R_TITLE), 28: ("B07.M03.Q05", R_TITLE), 29: ("B07.M03.Q06", R_TITLE), 30: ("B07.M03.Q07", R_TITLE),
        31: ("B07.M03.Q08|B07.M03.Q09", R_TITLE), 32: ("B07.M03.Q08|B07.M03.Q10", R_TITLE), 33: ("B07.M03.Q11", R_TITLE),
        34: ("B07.M03.Q12", R_TITLE), 35: ("B07.M04.Q01|B07.M04.Q03", "filogenez umumiy tavsifi"),
        36: ("B07.M04.Q01", R_TITLE), 37: ("B07.M04.Q02", R_TITLE), 38: ("B07.M04.Q03", R_TITLE), 39: ("B07.M04.Q04", R_TITLE),
        40: ("B07.M04.Q05", R_TITLE), 41: ("B07.M04.Q06", R_TITLE), 42: ("B07.M04.Q07", R_TITLE), 43: ("B07.M04.Q08", R_TITLE),
        44: ("B07.M04.Q09", R_TITLE),
    },
}

# ------------------------------------------------------------------ nomzodlar ichidan tanlash: belgilovchi atamalar
# Savol matnida FAQAT bitta nomzodning atamasi uchrasa — shu tanlanadi (STRONG). Aks holda PENDING.
KEYWORDS = {
    "B05.M01.Q04": r"ichki muhit|plazma|eritrotsit|trombotsit|to.qima suyuqlig",
    "B05.M01.Q05": r"qon guruh|agglyutinogen|agglyutinin|rezus",
    "B05.M01.Q06": r"qon quy|donor|resipiyent",
    "B05.M01.Q07": r"immunitet|vaksina|antitana|antigen|zardob|fagotsit",
    "B05.M01.Q01": r"to.qima", "B05.M01.Q02": r"organ(lar)? sistema|bez(lar)?\b|gormon",
    "B05.M01.Q08": r"gigiyena|sog.lom turmush",
    "B05.M02.Q03": r"hazm|nafas|ayirish|buyrak|siydik|o.pka|oshqozon|ichak",
    "B05.M02.Q05": r"gigiyena", "B05.M02.Q06": r"yuqumli|dizenteriya|vabo|gijja|infeksi|mikrob|parazit",
    "B05.M03.Q01": r"nerv sistema|miya|neyron|refleks yoyi", "B05.M03.Q09": r"alkogol|nikotin|narkoti|giyohvand|tamaki|chekish",
    "B05.M03.Q04": r"oliy nerv|shartli|shartsiz|refleks",
    "B02.M01.Q05": r"yaxlit", "B02.M01.Q06": r"organoid|mitoxondri|ribosoma|golji|lizosoma|plastida|endoplazmatik|membrana|yadro",
    "B02.M01.Q07": r"prokariot|bakteriya|o.simlik hujayra|hayvon hujayra|zamburug. hujayra|qiyos",
    "B02.M01.Q02": r"hujayra nazariya|ta.limot",
    "B02.M02.Q01": r"makroelement|mikroelement|element", "B02.M02.Q02": r"\bsuv\b|anorganik|tuz(lar)?\b|ion",
    "B02.M02.Q03": r"biopolimer|biomolekula|monomer|polimer",
    "B02.M03.Q01": r"moddalar almashinuv|metabolizm", "B02.M03.Q02": r"plastik almashinuv|assimilyatsiya",
    "B02.M03.Q03": r"oqsil biosintez|transkripsiya|translyatsiya|ribosoma|irnk|trnk|kodon|antikodon",
    "B02.M03.Q04": r"\batf\b|energetik va plastik|dissimilyatsiya",
    "B02.M03.Q05": r"glikoliz|kislorodsiz bosqich|kislorodli bosqich|tayyorgarlik bosqich|krebs|energetik almashinuv",
    "B02.M03.Q07": r"fotosintez", "B02.M03.Q08": r"fotosintez bosqich",
    "B02.M03.Q09": r"yorug.lik bosqich|qorong.ilik bosqich|kalvin|fotoliz",
    "B02.M03.Q10": r"xemosintez", "B02.M03.Q11": r"xemosintezlovchi|nitrifikator|temir bakteriya|oltingugurt bakteriya",
    "B02.M04.Q01": r"ko.payishning ahamiyat", "B02.M04.Q02": r"gametogenez|spermatogenez|ovogenez|spermatozoid|tuxum hujayra",
    "B02.M04.Q03": r"jinssiz|vegetativ ko.payish|kurtaklanish|sporalar? orqali|bo.linib ko.payish|jinsiy ko.payish",
    "B02.M04.Q04": r"embrional|postembrional|blastula|gastrula|neyrula|zigota",
    "B02.M04.Q06": r"qo.sh urug.lanish|gulli o.simlik|chang naychasi|murtak xalta",
    "B02.M04.Q07": r"ichki urug.lanish|tashqi urug.lanish",
    "B02.M04.Q08": r"ontogenez", "B02.M04.Q09": r"to.g.ri rivojlanish|metamorfoz|chala o.zgarish|to.liq o.zgarish",
    "B02.M04.Q10": r"ontogenez davr|qarilik|voyaga yetish", "B02.M04.Q11": r"embrional|postembrional",
    "B02.M05.Q01": r"xromosoma", "B02.M05.Q02": r"somatik|jinsiy hujayra|gaploid|diploid",
    "B02.M05.Q03": r"interfaza|hayot sikli|hujayra sikli", "B02.M05.Q04": r"mitoz",
    "B02.M05.Q05": r"meyoz|konyugatsiya|krossingover", "B02.M05.Q06": r"profaza|metafaza|anafaza|telofaza",
    "B02.M06.Q01": r"irsiyat", "B02.M06.Q02": r"genotip|fenotip|allel|gomozigot|geterozigot|dominant|retsessiv",
    "B02.M06.Q03": r"sitologik asos", "B02.M06.Q04": r"mendel|monoduragay|diduragay|poliduragay|tahliliy chatishtir",
    "B02.M06.Q05": r"birikkan holda|morgan|krossingover|morganid", "B02.M06.Q06": r"jins genetika|jinsni aniqla|x xromosoma|y xromosoma",
    "B02.M06.Q07": r"jinsga birikkan|jins bilan bog.liq|gemofiliya|daltonizm",
    "B02.M06.Q08": r"komplementar|epistaz|polimer|noallel", "B02.M06.Q11": r"genealogik|egizak|sitogenetik|dermatoglif|usul",
    "B02.M06.Q12": r"salomatlik", "B02.M06.Q13": r"irsiy kasallik|daun|klaynfelter|shereshevskiy|fenilketonuriya",
    "B02.M06.Q14": r"reproduktiv", "B02.M06.Q15": r"masala",
    "B02.M07.Q01": r"o.zgaruvchanlik", "B02.M07.Q02": r"modifikatsion|fenotipik o.zgaruvchan",
    "B02.M07.Q03": r"reaksiya normasi", "B02.M07.Q04": r"mutatsion|kombinativ|genotipik o.zgaruvchan",
    "B02.M07.Q05": r"mutatsiya|mutagen|poliploid|gen mutatsiya|xromosoma mutatsiya",
    "B02.M08.Q05": r"duragaylash|tanlash|inbriding|autbriding|geteroz", "B02.M08.Q06": r"shtamm|nav|zot",
    "B02.M08.Q14": r"hayvon", "B02.M08.Q15": r"gibridoma|monoklonal",
    "B02.M08.Q16": r"biotexnologiya", "B02.M08.Q17": r"genofond|qishloq xo.jalig", "B02.M08.Q18": r"o.zbekiston",
    "B01.M01.Q01": r"o.rganish usul|biologiya fani|bo.limlari|tarixi", "B01.M01.Q02": r"tuzilish daraja|darajasi",
    "B01.M01.Q04": r"prokariot|bakteriya|ko.k.yashil", "B01.M01.Q05": r"zamburug|lishayni",
    "B04.M01.Q01": r"o.simliklar dunyosi", "B04.M02.Q01": r"hayotiy shakl|xilma-xil",
    "B04.M03.Q02": r"tuzilish|ko.payish", "B03.M01.Q02": r"sistematik|tur\b|avlod|oila|turkum|sinf|tip\b|dunyo",
    "B04.M03.Q07": r"yassi chuvalchang|so.rg.ichli|tasmasimon|jigar qurti|exinokokk|lentets",
    "B04.M03.Q08": r"to.garak chuvalchang|askarida|ostritsa|trixinella|halqali",
    "B07.M01.Q02": r"ekosistema darajasi", "B07.M01.Q03": r"biogeotsenoz",
    "B07.M01.Q05": r"yashash muhit", "B07.M01.Q06": r"suv muhit|gidrobiont|plankton|bentos|nekton",
    "B07.M01.Q08": r"omil", "B07.M01.Q09": r"yorug.lik|harorat|namlik|tuproq|topografik",
    "B07.M02.Q01": r"trofik|mahsuldorlik|oziq zanjir", "B07.M02.Q05": r"o.zbekiston|markaziy osiyo|cho.l|tog.",
    "B07.M02.Q07": r"sun.iy|agrotsenoz|farq|o.xshash",
    "B07.M03.Q01": r"biosfera darajasi", "B07.M03.Q02": r"vernadskiy|ta.limot",
    "B07.M03.Q08": r"biosfera evolutsiya", "B07.M03.Q09": r"biogenez|hayotning paydo", "B07.M03.Q10": r"noogenez|noosfera",
    "B07.M04.Q01": r"vegetativ organ|filogenez", "B07.M04.Q03": r"hayvon",
    "B06.M01.Q02": r"moslanish", "B06.M02.Q05": r"moslanish|moslanuvchan",
    "B06.M02.Q08": r"yangi tur|tur paydo", "B06.M02.Q09": r"geografik|ekologik tur|allopatrik|simpatrik|usul",
    "B06.M03.Q01": r"yo.nalish", "B06.M03.Q02": r"progress|regress|aromorfoz|idioadaptatsiya|degeneratsiya|arogenez|allogenez|katagenez",
    "B06.M03.Q04": r"aromorfoz",
    "B04.M01.Q02": r"ildiz|poya|barg|gul\b|gullar|meva|urug.|novda|kurtak|to.qima",
    "B07.M01.Q10": r"biotik", "B07.M01.Q11": r"antropogen",
}
_KW = {k: re.compile(v, re.I) for k, v in KEYWORDS.items()}

STOP = {"hujayra", "organizm", "tirik", "biologik", "umumiy", "asosiy", "tavsifi", "haqida", "ularning", "qonuniyatlari",
        "xususiyatlari", "sistemasi", "tuzilishi", "vazifalari", "ahamiyati", "inson", "hayotning", "bilan", "olish"}


def _stems(s: str) -> set[str]:
    s = re.sub(r"[‘’'`ʻʼ]", "", s.lower())
    return {w[:6] for w in re.findall(r"[a-zа-я]{5,}", s) if w not in STOP}


def title_term_match(title: str, sub_name: str) -> bool:
    return bool(_stems(title) & _stems(sub_name))


def refine(cands: list[str], text: str) -> tuple[str | None, str]:
    hits = [c for c in cands if c in _KW and _KW[c].search(text)]
    if len(hits) == 1:
        return hits[0], f"savol matnida «{_KW[hits[0]].search(text).group(0)}» → {hits[0]} (nomzodlar: {' '.join(cands)})"
    return None, ""
