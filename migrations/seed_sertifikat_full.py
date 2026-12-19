# -*- coding: utf-8 -*-
"""Milliy Sertifikat — matematika o'quv dasturi (rasmiy tuzilma).

Manba: Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx
Tuzilma: 12 bo'lim -> 97 mavzu -> 230 qism mavzu

Ishga tushirish:
    python migrations/seed_sertifikat_full.py

Eski (mos kelmaydigan) mavzular arxivlanadi: section_no = 0 -> ko'rinmaydi.
"""
import asyncio
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select, update
from bot.database import SessionLocal, init_db, Topic, Subtopic, Subject

SUBJECT_ID = 1

DATA = [
 {
  "code": "ms01_001",
  "name": "Natural sonlar va ular ustida amallar",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 1,
  "subs": [
   {
    "src": 1,
    "name": "Raqam va xona tushunchasi; o'nlik sanoq sistemasi; sonni xona qo'shiluvchilariga yoyish (100a+10b+c)"
   },
   {
    "src": 2,
    "name": "Qo'shish, ayirish, ko'paytirish, bo'lish; amallar tartibi va xossalari (kommutativlik, assotsiativlik, distributivlik)"
   },
   {
    "src": 3,
    "name": "Raqamlardan eng katta/eng kichik son tuzish; raqamlari turlicha bo'lgan sonlar"
   },
   {
    "src": 4,
    "name": "Ketma-ket sonlar yig'indisi; ikki xonali/uch xonali sonlar yig'indisi shartga ko'ra"
   }
  ]
 },
 {
  "code": "ms01_002",
  "name": "Bo'linish belgilari, tub va murakkab sonlar",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 2,
  "subs": [
   {
    "src": 5,
    "name": "2, 3, 4, 5, 6, 8, 9, 10, 11, 25 ga bo'linish belgilari"
   },
   {
    "src": 6,
    "name": "Tub va murakkab sonlar; birga teng bo'lmagan bo'luvchilar"
   },
   {
    "src": 7,
    "name": "Eratosfen g'alviri; sonni tublikka tekshirish"
   },
   {
    "src": 8,
    "name": "Berilgan oraliqda ma'lum songa bo'linadigan/bo'linmaydigan sonlar soni va yig'indisi"
   }
  ]
 },
 {
  "code": "ms01_003",
  "name": "Tub ko'paytuvchilarga ajratish, EKUB va EKUK",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 3,
  "subs": [
   {
    "src": 9,
    "name": "Sonning kanonik yoyilmasi (tub ko'paytuvchilarga ajratish)"
   },
   {
    "src": 10,
    "name": "EKUB (eng katta umumiy bo'luvchi) va EKUK (eng kichik umumiy karrali) topish"
   },
   {
    "src": 11,
    "name": "EKUB(a;b)·EKUK(a;b)=a·b munosabati; o'zaro tub sonlar"
   },
   {
    "src": 12,
    "name": "Ko'paytmasi berilgan sonlar uchun EKUB/EKUK ning eng katta/kichik qiymati"
   }
  ]
 },
 {
  "code": "ms01_004",
  "name": "Bo'linuvchanlik. Bo'luvchilar soni va yig'indisi",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 4,
  "subs": [
   {
    "src": 13,
    "name": "Sonning natural bo'luvchilari sonini topish formulasi"
   },
   {
    "src": 14,
    "name": "Barcha bo'luvchilar yig'indisi va ko'paytmasi"
   },
   {
    "src": 15,
    "name": "Bo'linuvchanlikning asosiy xossalari"
   }
  ]
 },
 {
  "code": "ms01_005",
  "name": "Qoldiqli bo'lish. Oxirgi raqam",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 5,
  "subs": [
   {
    "src": 16,
    "name": "Qoldiqli bo'lish: a=bq+r; qoldiqlar arifmetikasi"
   },
   {
    "src": 17,
    "name": "Darajaning oxirgi raqami (raqamlar davriyligi); oxirgi ikki raqam"
   },
   {
    "src": 18,
    "name": "Sonning ma'lum xonasidagi raqamni topish"
   },
   {
    "src": 19,
    "name": "Sonning necha xonali ekanligini aniqlash (10 ning darajalari)"
   }
  ]
 },
 {
  "code": "ms01_006",
  "name": "Oddiy kasrlar va ular ustida amallar",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 6,
  "subs": [
   {
    "src": 20,
    "name": "Oddiy kasr, qisqartirish, umumiy maxrajga keltirish"
   },
   {
    "src": 21,
    "name": "Kasrlarni qo'shish, ayirish, ko'paytirish, bo'lish"
   },
   {
    "src": 22,
    "name": "Aralash sonlar; ko'p qavatli (murakkab) kasrlar"
   }
  ]
 },
 {
  "code": "ms01_007",
  "name": "O'nli va davriy o'nli kasrlar. Haqiqiy sonlar",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 7,
  "subs": [
   {
    "src": 23,
    "name": "O'nli kasrlar ustida amallar; yaxlitlash"
   },
   {
    "src": 24,
    "name": "Cheksiz davriy o'nli kasrni oddiy kasrga aylantirish"
   },
   {
    "src": 25,
    "name": "Haqiqiy sonlar ustida amallar; sonning butun va kasr qismi ([a], {a})"
   }
  ]
 },
 {
  "code": "ms01_008",
  "name": "Ratsional sonlar va modul",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 8,
  "subs": [
   {
    "src": 26,
    "name": "Ratsional va irratsional sonlar; sonlar o'qi"
   },
   {
    "src": 27,
    "name": "Modul (absolyut qiymat) va uning xossalari"
   },
   {
    "src": 28,
    "name": "Sonlarni taqqoslash; ildizli/darajali sonlarni tartiblash"
   }
  ]
 },
 {
  "code": "ms01_009",
  "name": "Nisbat, proporsiya, qism va foiz",
  "section_no": 1,
  "section": "Sonlar nazariyasi va ular ustida amallar",
  "icon": "🔢",
  "order": 9,
  "subs": [
   {
    "src": 29,
    "name": "Nisbat va proporsiya, proporsiyaning asosiy xossasi"
   },
   {
    "src": 30,
    "name": "To'g'ri va teskari proporsional bog'lanish"
   },
   {
    "src": 31,
    "name": "Foiz tushunchasi; sonning foizini va foizidan sonni topish"
   },
   {
    "src": 32,
    "name": "Foizli oshirish/kamaytirish; ketma-ket foizli o'zgarishlar; qism va ulush"
   }
  ]
 },
 {
  "code": "ms02_010",
  "name": "Daraja va uning xossalari, darajali ifodalar",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 10,
  "subs": [
   {
    "src": 33,
    "name": "Butun (musbat/manfiy) ko'rsatkichli daraja va xossalari"
   },
   {
    "src": 34,
    "name": "Sonning standart ko'rinishi"
   },
   {
    "src": 35,
    "name": "Darajali ifodalarni soddalashtirish va hisoblash"
   }
  ]
 },
 {
  "code": "ms02_011",
  "name": "Ratsional ko'rsatkichli daraja",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 11,
  "subs": [
   {
    "src": 36,
    "name": "Kasr (ratsional) ko'rsatkichli daraja ta'rifi"
   },
   {
    "src": 37,
    "name": "Ildiz va daraja o'rtasidagi bog'lanish; daraja xossalarini ildizlarga tatbiqi"
   },
   {
    "src": 38,
    "name": "Ratsional ko'rsatkichli darajali ifodalarni soddalashtirish"
   }
  ]
 },
 {
  "code": "ms02_012",
  "name": "O'lchov birliklar, birhadlar va algebraik ifodalar",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 12,
  "subs": [
   {
    "src": 39,
    "name": "Birhad, koeffitsient va birhad darajasi; standart shakl"
   },
   {
    "src": 40,
    "name": "O'lchov birliklari va ular ustida amallar"
   },
   {
    "src": 41,
    "name": "Algebraik ifoda qiymatini hisoblash"
   }
  ]
 },
 {
  "code": "ms02_013",
  "name": "Ko'phadlar va ular ustida amallar",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 13,
  "subs": [
   {
    "src": 42,
    "name": "Ko'phadlarni qo'shish, ayirish, ko'paytirish"
   },
   {
    "src": 43,
    "name": "Ko'phadni ko'phadga bo'lish; Bezu teoremasi va Gorner sxemasi"
   },
   {
    "src": 44,
    "name": "Ko'phad ildizlari; ildizlar va koeffitsientlar bog'lanishi"
   }
  ]
 },
 {
  "code": "ms02_014",
  "name": "Qisqa ko'paytirish formulalari",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 14,
  "subs": [
   {
    "src": 45,
    "name": "(a±b)², a²−b² (kvadratlar ayirmasi)"
   },
   {
    "src": 46,
    "name": "(a±b)³, a³±b³ (kublar yig'indisi va ayirmasi)"
   },
   {
    "src": 47,
    "name": "Maxsus ayniyatlar; formulalar yordamida ifoda qiymatini topish"
   }
  ]
 },
 {
  "code": "ms02_015",
  "name": "Ko'paytuvchilarga ajratish",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 15,
  "subs": [
   {
    "src": 48,
    "name": "Umumiy ko'paytuvchini qavsdan chiqarish; guruhlash usuli"
   },
   {
    "src": 49,
    "name": "Qisqa ko'paytirish formulalari yordamida ajratish"
   },
   {
    "src": 50,
    "name": "Kvadrat uchhadni ko'paytuvchilarga ajratish (ax²+bx+c)"
   }
  ]
 },
 {
  "code": "ms02_016",
  "name": "Algebraik kasrlar",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 16,
  "subs": [
   {
    "src": 51,
    "name": "Algebraik kasrni qisqartirish; umumiy maxraj"
   },
   {
    "src": 52,
    "name": "Algebraik kasrlar ustida amallar"
   },
   {
    "src": 53,
    "name": "Murakkab ratsional ifodalarni soddalashtirish"
   }
  ]
 },
 {
  "code": "ms02_017",
  "name": "Arifmetik kvadrat ildiz va ildizli ifodalar",
  "section_no": 2,
  "section": "Algebraik ifodalar va shakl almashtirishlar",
  "icon": "🧮",
  "order": 17,
  "subs": [
   {
    "src": 54,
    "name": "Arifmetik kvadrat ildiz va uning xossalari; √(a²)=|a|"
   },
   {
    "src": 55,
    "name": "Ildizli ifodalarni soddalashtirish va hisoblash"
   },
   {
    "src": 56,
    "name": "Kasr maxrajini irratsionallikdan qutqarish"
   },
   {
    "src": 57,
    "name": "Qo'shaloq (ichma-ich) radikallar: √(a±√b) ko'rinishini soddalashtirish"
   },
   {
    "src": 58,
    "name": "n-darajali ildiz va uning xossalari"
   }
  ]
 },
 {
  "code": "ms03_018",
  "name": "Chiziqli tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 18,
  "subs": [
   {
    "src": 59,
    "name": "Chiziqli tenglamani yechish; parametrli chiziqli tenglama"
   },
   {
    "src": 60,
    "name": "Tenglama yechimlari soni (yagona, cheksiz, yechimsiz)"
   }
  ]
 },
 {
  "code": "ms03_019",
  "name": "Chiziqli tenglamalar sistemasi",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 19,
  "subs": [
   {
    "src": 61,
    "name": "O'rniga qo'yish, qo'shish (algebraik) usullari"
   },
   {
    "src": 62,
    "name": "Sistema yechimlari soni; parametrli sistemalar"
   }
  ]
 },
 {
  "code": "ms03_020",
  "name": "Kvadrat tenglama va Viyet teoremasi",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 20,
  "subs": [
   {
    "src": 63,
    "name": "Diskriminant; kvadrat tenglama ildizlari formulasi"
   },
   {
    "src": 64,
    "name": "Viyet teoremasi va ildizlarning simmetrik ifodalari (1/x1+1/x2, x1²+x2² va h.k.)"
   },
   {
    "src": 65,
    "name": "Keltirilgan kvadrat tenglama tuzish; ildizlarning joylashuvi (belgilar bo'yicha)"
   }
  ]
 },
 {
  "code": "ms03_021",
  "name": "Ratsional va yuqori darajali tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 21,
  "subs": [
   {
    "src": 66,
    "name": "Kasr-ratsional tenglamalar; ODZ"
   },
   {
    "src": 67,
    "name": "Bikvadrat tenglamalar; yangi o'zgaruvchi kiritish"
   },
   {
    "src": 68,
    "name": "Simmetrik (qaytma) tenglamalar; guruhlab yechish"
   }
  ]
 },
 {
  "code": "ms03_022",
  "name": "Nochiziqli tenglamalar sistemasi",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 22,
  "subs": [
   {
    "src": 69,
    "name": "Ikkinchi va yuqori darajali tenglamalar sistemasi"
   },
   {
    "src": 70,
    "name": "Simmetrik sistemalar; yangi o'zgaruvchi kiritish"
   }
  ]
 },
 {
  "code": "ms03_023",
  "name": "Modulli ifodalar va tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 23,
  "subs": [
   {
    "src": 71,
    "name": "Modul ta'rifi va xossalari; modul ostidagi ifoda belgisi"
   },
   {
    "src": 72,
    "name": "Bir va bir nechta modulli tenglamalar"
   },
   {
    "src": 73,
    "name": "Modulli tenglamaning geometrik talqini"
   }
  ]
 },
 {
  "code": "ms03_024",
  "name": "Irratsional tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 24,
  "subs": [
   {
    "src": 74,
    "name": "Ildizli (irratsional) tenglamalar; ODZ va tekshirish"
   },
   {
    "src": 75,
    "name": "Kvadratga oshirish; yangi o'zgaruvchi kiritish"
   }
  ]
 },
 {
  "code": "ms03_025",
  "name": "Ko'rsatkichli tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 25,
  "subs": [
   {
    "src": 76,
    "name": "Bir asosga keltirish; yangi o'zgaruvchi kiritish"
   },
   {
    "src": 77,
    "name": "Bir jinsli ko'rsatkichli tenglamalar"
   }
  ]
 },
 {
  "code": "ms03_026",
  "name": "Logarifmik tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 26,
  "subs": [
   {
    "src": 78,
    "name": "Logarifm ta'rifi va xossalari; potensirlash"
   },
   {
    "src": 79,
    "name": "Yangi o'zgaruvchi kiritish; asosga ko'ra logarifm"
   },
   {
    "src": 80,
    "name": "ODZ ni hisobga olish"
   }
  ]
 },
 {
  "code": "ms03_027",
  "name": "Trigonometrik tenglamalar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 27,
  "subs": [
   {
    "src": 81,
    "name": "Eng sodda trigonometrik tenglamalar (sinx=a, cosx=a, tgx=a)"
   },
   {
    "src": 82,
    "name": "Yangi o'zgaruvchi; bir jinsli tenglamalar; yordamchi burchak usuli"
   },
   {
    "src": 83,
    "name": "Berilgan oraliqdagi ildizlar soni va yig'indisini topish"
   }
  ]
 },
 {
  "code": "ms03_028",
  "name": "Parametrli tenglama va tengsizliklar",
  "section_no": 3,
  "section": "Tenglamalar",
  "icon": "⚖️",
  "order": 28,
  "subs": [
   {
    "src": 84,
    "name": "Parametrga bog'liq yechimlar sonini aniqlash"
   },
   {
    "src": 85,
    "name": "Grafik usul; ildizlar joylashuviga oid masalalar"
   }
  ]
 },
 {
  "code": "ms04_029",
  "name": "Chiziqli tengsizlik va tengsizliklar sistemasi",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 29,
  "subs": [
   {
    "src": 86,
    "name": "Chiziqli tengsizlikni yechish; sonli oraliqlar"
   },
   {
    "src": 87,
    "name": "Tengsizliklar sistemasi; butun/natural yechimlar"
   }
  ]
 },
 {
  "code": "ms04_030",
  "name": "Kvadrat va ratsional tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 30,
  "subs": [
   {
    "src": 88,
    "name": "Kvadrat tengsizliklar; oraliqlar (intervallar) usuli"
   },
   {
    "src": 89,
    "name": "Kasr-ratsional tengsizliklar; belgilar usuli"
   }
  ]
 },
 {
  "code": "ms04_031",
  "name": "Modulli tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 31,
  "subs": [
   {
    "src": 90,
    "name": "Modulli tengsizliklarni yechish; |f(x)|<g(x) va |f(x)|>g(x)"
   },
   {
    "src": 91,
    "name": "Ikki tomonlama va murakkab modulli tengsizliklar"
   }
  ]
 },
 {
  "code": "ms04_032",
  "name": "Irratsional tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 32,
  "subs": [
   {
    "src": 92,
    "name": "Ildizli tengsizliklar; ODZ va ekvivalent almashtirishlar"
   }
  ]
 },
 {
  "code": "ms04_033",
  "name": "Ko'rsatkichli tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 33,
  "subs": [
   {
    "src": 93,
    "name": "Bir asosga keltirish; asos 1 dan katta/kichik holatlar"
   },
   {
    "src": 94,
    "name": "Yangi o'zgaruvchi kiritish"
   }
  ]
 },
 {
  "code": "ms04_034",
  "name": "Logarifmik tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 34,
  "subs": [
   {
    "src": 95,
    "name": "Asos 1 dan katta va 1 dan kichik holatlar; ODZ"
   },
   {
    "src": 96,
    "name": "Yangi o'zgaruvchi; ratsional-logarifmik tengsizliklar"
   }
  ]
 },
 {
  "code": "ms04_035",
  "name": "Trigonometrik tengsizliklar",
  "section_no": 4,
  "section": "Tengsizliklar",
  "icon": "📈",
  "order": 35,
  "subs": [
   {
    "src": 97,
    "name": "Eng sodda trigonometrik tengsizliklar (birlik aylana yordamida)"
   }
  ]
 },
 {
  "code": "ms05_036",
  "name": "Funksiya tushunchasi va uning xossalari",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 36,
  "subs": [
   {
    "src": 98,
    "name": "Aniqlanish sohasi (ODZ) va qiymatlar sohasi"
   },
   {
    "src": 99,
    "name": "Juft va toq funksiyalar; davriylik"
   },
   {
    "src": 100,
    "name": "Monotonlik (o'suvchi/kamayuvchi); nol o'rinlar; grafik"
   }
  ]
 },
 {
  "code": "ms05_037",
  "name": "Chiziqli funksiya",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 37,
  "subs": [
   {
    "src": 101,
    "name": "y=kx+b; grafigi; burchak koeffitsienti va uning ma'nosi"
   },
   {
    "src": 102,
    "name": "Chiziqli funksiya xossalari; grafiklarning o'zaro joylashuvi"
   }
  ]
 },
 {
  "code": "ms05_038",
  "name": "Kvadrat funksiya",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 38,
  "subs": [
   {
    "src": 103,
    "name": "Parabola; uchi, simmetriya o'qi, tarmoqlar yo'nalishi"
   },
   {
    "src": 104,
    "name": "Kesmadagi eng katta va eng kichik qiymat"
   },
   {
    "src": 105,
    "name": "Koeffitsientlar ishorasini grafik bo'yicha aniqlash; ildizlar joylashuvi"
   }
  ]
 },
 {
  "code": "ms05_039",
  "name": "Teskari funksiya",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 39,
  "subs": [
   {
    "src": 106,
    "name": "Teskari funksiya ta'rifi va uni topish"
   },
   {
    "src": 107,
    "name": "To'g'ri va teskari funksiya grafiklarining simmetriyasi"
   }
  ]
 },
 {
  "code": "ms05_040",
  "name": "Funksiyalar kompozitsiyasi va funksional tenglamalar",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 40,
  "subs": [
   {
    "src": 108,
    "name": "Murakkab funksiya f(g(x)); qiymat va soha topish"
   },
   {
    "src": 109,
    "name": "Funksional tenglamalar (f(x) va f(1/x), f(x) va f(-x) bog'lanishi)"
   }
  ]
 },
 {
  "code": "ms05_041",
  "name": "Ko'rsatkichli va logarifmik funksiya",
  "section_no": 5,
  "section": "Funksiyalar",
  "icon": "📉",
  "order": 41,
  "subs": [
   {
    "src": 110,
    "name": "Ko'rsatkichli funksiya y=aˣ: xossalari va grafigi"
   },
   {
    "src": 111,
    "name": "Logarifmik funksiya y=logₐx: xossalari va grafigi; monotonlik"
   }
  ]
 },
 {
  "code": "ms06_042",
  "name": "Arifmetik progressiya",
  "section_no": 6,
  "section": "Progressiyalar va ketma-ketliklar",
  "icon": "🔁",
  "order": 42,
  "subs": [
   {
    "src": 112,
    "name": "n-hadi formulasi; ayirma (d); xarakteristik xossa"
   },
   {
    "src": 113,
    "name": "Hadlar orasidagi bog'lanishlar"
   }
  ]
 },
 {
  "code": "ms06_043",
  "name": "Arifmetik progressiya yig'indisi",
  "section_no": 6,
  "section": "Progressiyalar va ketma-ketliklar",
  "icon": "🔁",
  "order": 43,
  "subs": [
   {
    "src": 114,
    "name": "Dastlabki n ta had yig'indisi formulalari (Sₙ)"
   },
   {
    "src": 115,
    "name": "Yig'indiga oid masalalar; sonlar orasiga had qo'yish"
   }
  ]
 },
 {
  "code": "ms06_044",
  "name": "Geometrik progressiya",
  "section_no": 6,
  "section": "Progressiyalar va ketma-ketliklar",
  "icon": "🔁",
  "order": 44,
  "subs": [
   {
    "src": 116,
    "name": "n-hadi formulasi; maxraj (q); xarakteristik xossa"
   },
   {
    "src": 117,
    "name": "Dastlabki n ta had yig'indisi"
   }
  ]
 },
 {
  "code": "ms06_045",
  "name": "Cheksiz kamayuvchi geometrik progressiya",
  "section_no": 6,
  "section": "Progressiyalar va ketma-ketliklar",
  "icon": "🔁",
  "order": 45,
  "subs": [
   {
    "src": 118,
    "name": "Cheksiz kamayuvchi geometrik progressiya yig'indisi (|q|<1)"
   }
  ]
 },
 {
  "code": "ms06_046",
  "name": "Ketma-ketliklar",
  "section_no": 6,
  "section": "Progressiyalar va ketma-ketliklar",
  "icon": "🔁",
  "order": 46,
  "subs": [
   {
    "src": 119,
    "name": "Rekurrent berilgan ketma-ketliklar"
   },
   {
    "src": 120,
    "name": "Teleskopik yig'indilar; ketma-ketlik hadlari yig'indisi"
   }
  ]
 },
 {
  "code": "ms07_047",
  "name": "Trigonometriya. Asosiy tushunchalar",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 47,
  "subs": [
   {
    "src": 121,
    "name": "Radian va gradus; burchakni o'lchov birliklari; yoy uzunligi"
   },
   {
    "src": 122,
    "name": "Birlik aylana; choraklarda funksiyalar ishorasi"
   }
  ]
 },
 {
  "code": "ms07_048",
  "name": "Trigonometrik funksiya qiymatlari",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 48,
  "subs": [
   {
    "src": 123,
    "name": "Asosiy burchaklar uchun jadval qiymatlari"
   },
   {
    "src": 124,
    "name": "Nuqtani burchakka burish va chorakni aniqlash"
   }
  ]
 },
 {
  "code": "ms07_049",
  "name": "Asosiy trigonometrik ayniyatlar",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 49,
  "subs": [
   {
    "src": 125,
    "name": "sin²α+cos²α=1; tgα·ctgα=1 va boshqa bog'lanishlar"
   },
   {
    "src": 126,
    "name": "Bitta funksiya orqali qolganlarini ifodalash"
   }
  ]
 },
 {
  "code": "ms07_050",
  "name": "Keltirish formulalari va uchburchak teoremalari",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 50,
  "subs": [
   {
    "src": 127,
    "name": "Keltirish formulalari"
   },
   {
    "src": 128,
    "name": "Uchburchakda sinuslar va kosinuslar teoremasi"
   }
  ]
 },
 {
  "code": "ms07_051",
  "name": "Qo'shish formulalari",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 51,
  "subs": [
   {
    "src": 129,
    "name": "sin(α±β), cos(α±β), tg(α±β) formulalari"
   }
  ]
 },
 {
  "code": "ms07_052",
  "name": "Ikkilangan va yarim burchak formulalari",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 52,
  "subs": [
   {
    "src": 130,
    "name": "Ikkilangan burchak: sin2α, cos2α, tg2α"
   },
   {
    "src": 131,
    "name": "Yarim burchak formulalari; darajani pasaytirish"
   }
  ]
 },
 {
  "code": "ms07_053",
  "name": "Yig'indi va ko'paytma uchun formulalar",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 53,
  "subs": [
   {
    "src": 132,
    "name": "Trigonometrik funksiyalar yig'indisini ko'paytmaga aylantirish"
   },
   {
    "src": 133,
    "name": "Ko'paytmani yig'indiga aylantirish"
   }
  ]
 },
 {
  "code": "ms07_054",
  "name": "Teskari trigonometrik funksiyalar",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 54,
  "subs": [
   {
    "src": 134,
    "name": "arcsin, arccos, arctg, arcctg qiymatlari va xossalari"
   },
   {
    "src": 135,
    "name": "Teskari trigonometrik funksiyalar ustida amallar"
   }
  ]
 },
 {
  "code": "ms07_055",
  "name": "Trigonometrik funksiyalar va ularning xossalari",
  "section_no": 7,
  "section": "Trigonometriya",
  "icon": "📐",
  "order": 55,
  "subs": [
   {
    "src": 136,
    "name": "Funksiyalar davriyligi, juft/toqligi, qiymatlar sohasi"
   },
   {
    "src": 137,
    "name": "Eng kichik musbat davrni topish; grafiklar"
   }
  ]
 },
 {
  "code": "ms08_056",
  "name": "Hosila. Sodda funksiyalar hosilasi",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 56,
  "subs": [
   {
    "src": 138,
    "name": "Hosila ta'rifi; asosiy elementar funksiyalar hosilasi"
   },
   {
    "src": 139,
    "name": "Yig'indi, ko'paytma, bo'linma hosilasi qoidalari"
   }
  ]
 },
 {
  "code": "ms08_057",
  "name": "Murakkab funksiya hosilasi",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 57,
  "subs": [
   {
    "src": 140,
    "name": "Murakkab funksiyani differensiallash"
   },
   {
    "src": 141,
    "name": "Ko'rsatkichli, logarifmik, trigonometrik funksiyalar hosilasi"
   }
  ]
 },
 {
  "code": "ms08_058",
  "name": "Hosilaning geometrik va mexanik ma'nosi",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 58,
  "subs": [
   {
    "src": 142,
    "name": "Urinma tenglamasi; burchak koeffitsienti"
   },
   {
    "src": 143,
    "name": "Mexanik ma'no: tezlik va tezlanish"
   }
  ]
 },
 {
  "code": "ms08_059",
  "name": "Funksiyani hosila yordamida tekshirish",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 59,
  "subs": [
   {
    "src": 144,
    "name": "Monotonlik oraliqlari; statsionar va ekstremum nuqtalar"
   },
   {
    "src": 145,
    "name": "Lokal maksimum va minimum; grafikni tekshirish"
   }
  ]
 },
 {
  "code": "ms08_060",
  "name": "Eng katta va eng kichik qiymat",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 60,
  "subs": [
   {
    "src": 146,
    "name": "Kesmada funksiyaning eng katta/eng kichik qiymati"
   },
   {
    "src": 147,
    "name": "Amaliy optimallashtirish masalalari (eng kam sarf, eng katta hajm/yuza)"
   }
  ]
 },
 {
  "code": "ms08_061",
  "name": "Boshlang'ich funksiya va aniqmas integral",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 61,
  "subs": [
   {
    "src": 148,
    "name": "Boshlang'ich funksiya; aniqmas integral va xossalari"
   },
   {
    "src": 149,
    "name": "Berilgan nuqtadan o'tuvchi boshlang'ich funksiyani topish"
   }
  ]
 },
 {
  "code": "ms08_062",
  "name": "Aniq integral va yuza",
  "section_no": 8,
  "section": "Matematik analiz asoslari",
  "icon": "∫",
  "order": 62,
  "subs": [
   {
    "src": 150,
    "name": "Aniq integral; Nyuton-Leybnits formulasi"
   },
   {
    "src": 151,
    "name": "Egri chiziqli trapetsiya va figuralar yuzi"
   },
   {
    "src": 152,
    "name": "Aylanish jismi hajmi"
   }
  ]
 },
 {
  "code": "ms09_063",
  "name": "Burchaklar, masofalar va parallel chiziqlar",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 63,
  "subs": [
   {
    "src": 153,
    "name": "Burchaklar va ular orasidagi munosabatlar; masofalar"
   },
   {
    "src": 154,
    "name": "Parallel to'g'ri chiziqlarda hosil bo'lgan burchaklar"
   }
  ]
 },
 {
  "code": "ms09_064",
  "name": "Uchburchakda burchaklar va uchburchak tengsizligi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 64,
  "subs": [
   {
    "src": 155,
    "name": "Uchburchak ichki va tashqi burchaklari"
   },
   {
    "src": 156,
    "name": "Uchburchak tengsizligi; tomonlar va burchaklar munosabati"
   }
  ]
 },
 {
  "code": "ms09_065",
  "name": "To'g'ri burchakli uchburchak",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 65,
  "subs": [
   {
    "src": 157,
    "name": "Pifagor teoremasi; metrik munosabatlar (balandlik, proyeksiyalar)"
   },
   {
    "src": 158,
    "name": "To'g'ri burchakli uchburchakda trigonometrik nisbatlar"
   }
  ]
 },
 {
  "code": "ms09_066",
  "name": "Sinuslar va kosinuslar teoremasi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 66,
  "subs": [
   {
    "src": 159,
    "name": "Sinuslar teoremasi va tashqi chizilgan aylana radiusi"
   },
   {
    "src": 160,
    "name": "Kosinuslar teoremasi; tomon va burchak topish"
   }
  ]
 },
 {
  "code": "ms09_067",
  "name": "Uchburchak yuzi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 67,
  "subs": [
   {
    "src": 161,
    "name": "Yuza formulalari: (1/2)a·h, (1/2)ab·sinC, Geron formulasi"
   },
   {
    "src": 162,
    "name": "Ichki/tashqi aylana orqali yuza (r·p, abc/4R)"
   }
  ]
 },
 {
  "code": "ms09_068",
  "name": "Bissektrisa, mediana va balandlik",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 68,
  "subs": [
   {
    "src": 163,
    "name": "Bissektrisa xossalari; bissektrisa uzunligi"
   },
   {
    "src": 164,
    "name": "Mediana xossalari; medianalar kesishish nuqtasi (og'irlik markazi)"
   },
   {
    "src": 165,
    "name": "Balandliklar; ortomarkaz"
   }
  ]
 },
 {
  "code": "ms09_069",
  "name": "Uchburchaklar tengligi va o'xshashligi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 69,
  "subs": [
   {
    "src": 166,
    "name": "Uchburchaklar tenglik alomatlari"
   },
   {
    "src": 167,
    "name": "O'xshashlik alomatlari; o'xshashlik koeffitsienti va yuzalar nisbati"
   }
  ]
 },
 {
  "code": "ms09_070",
  "name": "To'rtburchaklar",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 70,
  "subs": [
   {
    "src": 168,
    "name": "Parallelogramm, romb va ularning xossalari"
   },
   {
    "src": 169,
    "name": "To'g'ri to'rtburchak, kvadrat; diagonallar"
   },
   {
    "src": 170,
    "name": "Yuza va perimetr; koordinatalar bilan berilgan to'rtburchaklar"
   }
  ]
 },
 {
  "code": "ms09_071",
  "name": "Trapetsiya",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 71,
  "subs": [
   {
    "src": 171,
    "name": "Trapetsiya turlari; o'rta chiziq; xossalari"
   },
   {
    "src": 172,
    "name": "Trapetsiya yuzi; diagonallar va ular hosil qilgan uchburchaklar"
   }
  ]
 },
 {
  "code": "ms09_072",
  "name": "Ko'pburchaklar",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 72,
  "subs": [
   {
    "src": 173,
    "name": "Ko'pburchak ichki va tashqi burchaklari yig'indisi; diagonallar soni"
   },
   {
    "src": 174,
    "name": "Muntazam ko'pburchaklar (uchburchak, olti-, sakkiz-, o'n ikkiburchak) yuzi"
   }
  ]
 },
 {
  "code": "ms09_073",
  "name": "Aylana va doira",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 73,
  "subs": [
   {
    "src": 175,
    "name": "Aylana uzunligi va doira yuzi; sektor va segment"
   },
   {
    "src": 176,
    "name": "Aylana yoyi va markaziy burchak; radian bilan bog'lanish"
   }
  ]
 },
 {
  "code": "ms09_074",
  "name": "Aylanada burchaklar; vatar, urinma, kesuvchi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 74,
  "subs": [
   {
    "src": 177,
    "name": "Markaziy va ichki chizilgan burchaklar"
   },
   {
    "src": 178,
    "name": "Vatar, urinma va kesuvchining xossalari; urinma-kesuvchi munosabati"
   }
  ]
 },
 {
  "code": "ms09_075",
  "name": "Uchburchak va to'rtburchakka ichki/tashqi chizilgan aylana",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 75,
  "subs": [
   {
    "src": 179,
    "name": "Uchburchakka ichki va tashqi chizilgan aylana; radiuslar"
   },
   {
    "src": 180,
    "name": "To'rtburchak, trapetsiya va ko'pburchakka ichki/tashqi chizilgan aylana"
   }
  ]
 },
 {
  "code": "ms09_076",
  "name": "Koordinatalar sistemasi va vektorlar",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 76,
  "subs": [
   {
    "src": 181,
    "name": "Ikki nuqta orasidagi masofa; kesma o'rtasi"
   },
   {
    "src": 182,
    "name": "Vektorlar ustida amallar; vektor moduli va koordinatalari"
   },
   {
    "src": 183,
    "name": "Skalyar ko'paytma; vektorlar orasidagi burchak"
   }
  ]
 },
 {
  "code": "ms09_077",
  "name": "To'g'ri chiziq va aylana tenglamasi",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 77,
  "subs": [
   {
    "src": 184,
    "name": "To'g'ri chiziq tenglamasi; aylana tenglamasi"
   },
   {
    "src": 185,
    "name": "Chiziqlar kesishishi va o'zaro joylashuvi"
   }
  ]
 },
 {
  "code": "ms09_078",
  "name": "Cheva, Menelay, Karno va Styuart teoremalari",
  "section_no": 9,
  "section": "Planimetriya",
  "icon": "📏",
  "order": 78,
  "subs": [
   {
    "src": 186,
    "name": "Cheva va Menelay teoremalari"
   },
   {
    "src": 187,
    "name": "Karno va Styuart teoremalari"
   }
  ]
 },
 {
  "code": "ms10_079",
  "name": "Fazoda to'g'ri chiziq va tekisliklar",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 79,
  "subs": [
   {
    "src": 188,
    "name": "To'g'ri chiziq va tekisliklarning parallelligi va perpendikulyarligi"
   },
   {
    "src": 189,
    "name": "Og'ma, proyeksiya va perpendikulyar; ular orasidagi burchaklar va masofalar"
   },
   {
    "src": 190,
    "name": "Ikki yoqli burchak; uch perpendikulyar haqidagi teorema"
   }
  ]
 },
 {
  "code": "ms10_080",
  "name": "Kub va parallelepiped",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 80,
  "subs": [
   {
    "src": 191,
    "name": "Kub, to'g'ri burchakli parallelepiped, to'g'ri parallelepiped"
   },
   {
    "src": 192,
    "name": "Diagonallar, sirt va hajm; vektorlar bilan masalalar"
   }
  ]
 },
 {
  "code": "ms10_081",
  "name": "Prizma",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 81,
  "subs": [
   {
    "src": 193,
    "name": "To'g'ri va muntazam prizma; yon sirt, to'la sirt, hajm"
   },
   {
    "src": 194,
    "name": "Kesimlar; qirralar orasidagi burchaklar"
   }
  ]
 },
 {
  "code": "ms10_082",
  "name": "Piramida va kesik piramida",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 82,
  "subs": [
   {
    "src": 195,
    "name": "Muntazam piramida; apofema; yon qirra va yon yoq burchaklari"
   },
   {
    "src": 196,
    "name": "Piramida hajmi; kesik piramida sirti va hajmi"
   }
  ]
 },
 {
  "code": "ms10_083",
  "name": "Silindr",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 83,
  "subs": [
   {
    "src": 197,
    "name": "Silindr elementlari; yon sirt, to'la sirt, hajm"
   },
   {
    "src": 198,
    "name": "O'q kesimi; silindrga oid amaliy masalalar"
   }
  ]
 },
 {
  "code": "ms10_084",
  "name": "Konus va kesik konus",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 84,
  "subs": [
   {
    "src": 199,
    "name": "Konus elementlari (yasovchi, balandlik, radius); sirt va hajm"
   },
   {
    "src": 200,
    "name": "Konus yoyilmasi (sektor); kesik konus sirti va hajmi"
   }
  ]
 },
 {
  "code": "ms10_085",
  "name": "Shar va sfera",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 85,
  "subs": [
   {
    "src": 201,
    "name": "Shar va sfera; sirt yuzi va hajm"
   },
   {
    "src": 202,
    "name": "Shar kesimi; sferaga oid masalalar"
   }
  ]
 },
 {
  "code": "ms10_086",
  "name": "Jismlarning kombinatsiyalari",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 86,
  "subs": [
   {
    "src": 203,
    "name": "Prizma va shar, prizma va silindr kombinatsiyasi"
   },
   {
    "src": 204,
    "name": "Silindr va shar, konus va shar kombinatsiyasi"
   },
   {
    "src": 205,
    "name": "Piramida va shar; ichki/tashqi chizilgan jismlar"
   }
  ]
 },
 {
  "code": "ms10_087",
  "name": "Eng katta/kichik qiymatga oid fazoviy masalalar",
  "section_no": 10,
  "section": "Stereometriya",
  "icon": "🧊",
  "order": 87,
  "subs": [
   {
    "src": 206,
    "name": "Berilgan jismga ichki chizilgan eng katta hajmli jism"
   },
   {
    "src": 207,
    "name": "Amaliy optimallashtirish (idish, g'o'la, tarnov va h.k.)"
   }
  ]
 },
 {
  "code": "ms11_088",
  "name": "To'plamlar",
  "section_no": 11,
  "section": "To'plamlar, kombinatorika va ehtimollar nazariyasi",
  "icon": "🎲",
  "order": 88,
  "subs": [
   {
    "src": 208,
    "name": "To'plam amallari: birlashma, kesishma, ayirma, to'ldiruvchi"
   },
   {
    "src": 209,
    "name": "Qism to'plamlar soni; bo'sh va universal to'plam"
   },
   {
    "src": 210,
    "name": "Venn diagrammasi; elementlar sonini hisoblash"
   }
  ]
 },
 {
  "code": "ms11_089",
  "name": "Kombinatorika",
  "section_no": 11,
  "section": "To'plamlar, kombinatorika va ehtimollar nazariyasi",
  "icon": "🎲",
  "order": 89,
  "subs": [
   {
    "src": 211,
    "name": "Sanashning asosiy qoidalari (yig'indi va ko'paytma qoidasi)"
   },
   {
    "src": 212,
    "name": "O'rin almashtirish, joylashtirish va guruhlash"
   },
   {
    "src": 213,
    "name": "Sonlar va so'zlar tuzishga oid masalalar"
   }
  ]
 },
 {
  "code": "ms11_090",
  "name": "Nyuton binomi",
  "section_no": 11,
  "section": "To'plamlar, kombinatorika va ehtimollar nazariyasi",
  "icon": "🎲",
  "order": 90,
  "subs": [
   {
    "src": 214,
    "name": "Nyuton binomi yoyilmasi; binomial koeffitsientlar"
   },
   {
    "src": 215,
    "name": "Yoyilmaning umumiy hadi; koeffitsientlar yig'indisi"
   }
  ]
 },
 {
  "code": "ms11_091",
  "name": "Ehtimollar nazariyasi",
  "section_no": 11,
  "section": "To'plamlar, kombinatorika va ehtimollar nazariyasi",
  "icon": "🎲",
  "order": 91,
  "subs": [
   {
    "src": 216,
    "name": "Klassik ehtimol; qulay va barcha hollar"
   },
   {
    "src": 217,
    "name": "Hodisalar ustida amallar; bog'liq va bog'liqsiz hodisalar"
   },
   {
    "src": 218,
    "name": "Ehtimollarni qo'shish va ko'paytirish"
   }
  ]
 },
 {
  "code": "ms11_092",
  "name": "Ma'lumotlar tahlili va statistika elementlari",
  "section_no": 11,
  "section": "To'plamlar, kombinatorika va ehtimollar nazariyasi",
  "icon": "🎲",
  "order": 92,
  "subs": [
   {
    "src": 219,
    "name": "O'rtacha qiymat, moda, mediana"
   },
   {
    "src": 220,
    "name": "Ma'lumotlarni tahlil qilish va diagrammalar"
   }
  ]
 },
 {
  "code": "ms12_093",
  "name": "Harakatga oid masalalar",
  "section_no": 12,
  "section": "Matnli va amaliy masalalar",
  "icon": "📝",
  "order": 93,
  "subs": [
   {
    "src": 221,
    "name": "Yo'l, tezlik va vaqt bog'lanishi; o'rtacha tezlik"
   },
   {
    "src": 222,
    "name": "Oqim bo'yicha va oqimga qarshi harakat; uchrashuv va quvish"
   }
  ]
 },
 {
  "code": "ms12_094",
  "name": "Ishga (unumdorlikka) oid masalalar",
  "section_no": 12,
  "section": "Matnli va amaliy masalalar",
  "icon": "📝",
  "order": 94,
  "subs": [
   {
    "src": 223,
    "name": "Birgalikda bajarilgan ish; unumdorlik"
   },
   {
    "src": 224,
    "name": "Quvurlar va basseyn (to'ldirish/bo'shatish) masalalari"
   }
  ]
 },
 {
  "code": "ms12_095",
  "name": "Aralashma va qotishma masalalari",
  "section_no": 12,
  "section": "Matnli va amaliy masalalar",
  "icon": "📝",
  "order": 95,
  "subs": [
   {
    "src": 225,
    "name": "Aralashma tarkibidagi ulush va foiz"
   },
   {
    "src": 226,
    "name": "Qotishma, eritma konsentratsiyasi masalalari"
   }
  ]
 },
 {
  "code": "ms12_096",
  "name": "Foiz va moliyaviy masalalar",
  "section_no": 12,
  "section": "Matnli va amaliy masalalar",
  "icon": "📝",
  "order": 96,
  "subs": [
   {
    "src": 227,
    "name": "Oddiy va murakkab foiz; bank omonatlari"
   },
   {
    "src": 228,
    "name": "Foyda-zarar, chegirma va narx o'zgarishi masalalari"
   }
  ]
 },
 {
  "code": "ms12_097",
  "name": "Amaliy optimallashtirish masalalari",
  "section_no": 12,
  "section": "Matnli va amaliy masalalar",
  "icon": "📝",
  "order": 97,
  "subs": [
   {
    "src": 229,
    "name": "Eng kam material/vaqt/xarajat sarfi"
   },
   {
    "src": 230,
    "name": "Geometrik-amaliy masalalar (idish, list, tarnov, marshrut)"
   }
  ]
 }
]


async def main():
    await init_db()
    async with SessionLocal() as s:
        subj = (await s.execute(select(Subject).where(Subject.id == SUBJECT_ID))).scalar_one_or_none()
        if not subj:
            print("XATO: fan (subject_id=1) topilmadi")
            return

        new_codes = {d["code"] for d in DATA}

        # 1) Eski mavzularni arxivlash (o'chirmaymiz — tarix/progress saqlanadi)
        old = (await s.execute(
            select(Topic).where(Topic.subject_id == SUBJECT_ID, Topic.section_no > 0)
        )).scalars().all()
        archived = 0
        for t in old:
            if t.code not in new_codes:
                t.section_no = 0
                archived += 1

        # 2) Mavzular + qism mavzular
        added_t = updated_t = added_s = 0
        for d in DATA:
            t = (await s.execute(select(Topic).where(Topic.code == d["code"]))).scalar_one_or_none()
            if t is None:
                t = Topic(
                    code=d["code"], name_uz_lat=d["name"], name_uz_cyr=d["name"],
                    icon=d["icon"], order=d["order"], subject_id=SUBJECT_ID,
                    section_no=d["section_no"], section=d["section"],
                    target_goal="sertifikat",
                )
                s.add(t); await s.flush(); added_t += 1
            else:
                t.name_uz_lat = d["name"]; t.name_uz_cyr = d["name"]
                t.icon = d["icon"]; t.order = d["order"]
                t.section_no = d["section_no"]; t.section = d["section"]
                updated_t += 1

            have = {x.name for x in (await s.execute(
                select(Subtopic).where(Subtopic.topic_id == t.id))).scalars().all()}
            for i, sub in enumerate(d["subs"], 1):
                if sub["name"] not in have:
                    s.add(Subtopic(topic_id=t.id, name=sub["name"],
                                   order=i, source_id=sub["src"]))
                    added_s += 1

        await s.commit()

        total_t = len(DATA)
        total_s = sum(len(d["subs"]) for d in DATA)
        secs = len({d["section_no"] for d in DATA})
        print("Milliy Sertifikat dasturi yuklandi")
        print(f"   Bo'limlar: {secs}")
        print(f"   Mavzular:  {total_t}  (yangi {added_t}, yangilandi {updated_t})")
        print(f"   Qism mavzu: {total_s} (yangi {added_s})")
        print(f"   Arxivlandi (eski): {archived}")


if __name__ == "__main__":
    asyncio.run(main())
