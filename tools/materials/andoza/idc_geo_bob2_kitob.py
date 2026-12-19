# -*- coding: utf-8 -*-
"""IDC "Geometriya" 2-bobining 65 masalasini KITOBDAGI TARTIBDA bazaga yozadi.

Masala matni va chizmalari `IDC_geometriya_2-mavzu_asl.tex` faylidan
o'qiladi -- u kitob betma-bet ko'chirilgan (12--20-betlar, 65/65 masala,
46 chizma). Bu skript ularga yechim qadamlarini biriktiradi.

`source_number` = kitobdagi tartib raqami (1..65). Hujjat shu raqam
bo'yicha tuzilganda kitob bilan 1 ga 1 mos tushadi.

Eski (chizmasiz, chizmasi so'z bilan tasvirlangan) 65 qator o'chirilmaydi,
faqat `status` maydoni `superseded_kitob` ga o'zgartiriladi -- generator
faqat `qc_passed` qatorlarni oladi, shuning uchun ular hujjatga tushmaydi,
lekin bazada saqlanib qoladi.

Ishlatish:
    python tools/materials/andoza/idc_geo_bob2_kitob.py --tekshir
    python tools/materials/andoza/idc_geo_bob2_kitob.py
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ASL = (ILDIZ / "oquv_materiallari" / "matematika" /
       "IDC_geometriya_2-mavzu_asl.tex")
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-232.json"

SUBTOPIC = 154
KITOB = "IDC Geometriya"
MANBA_NOM = "IDC Geometriya, 2-bob"
DARAJA = {1: "Oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Qiyin"}

# masala -> usul tartibi (method_types."order")
USUL = {
    1: 5,
    2: 8, 5: 8,
    3: 1, 4: 1,
    6: 4, 7: 4, 8: 4, 53: 4, 54: 4, 55: 4, 56: 4,
    9: 10, 10: 10, 11: 10, 12: 10,
    13: 11, 14: 11, 15: 11, 16: 11,
    17: 11, 18: 11, 19: 11, 20: 11,
    21: 6, 22: 6, 23: 6, 24: 6, 25: 6,
    26: 12, 27: 12, 28: 12, 29: 12,
    30: 13, 31: 13, 32: 13,
    33: 14, 34: 14, 35: 14, 36: 14, 37: 14,
    38: 14, 39: 14, 40: 14, 41: 14, 42: 14,
    43: 15, 44: 15, 45: 15, 46: 15,
    47: 7, 48: 7, 49: 7, 50: 7, 65: 7,
    51: 2, 52: 2,
    57: 16, 58: 16, 59: 16, 60: 16,
    61: 17, 62: 17, 63: 17, 64: 17,
}

# masala -> qiyinlik bali (4 va 5 -- "Iqtidorli o'quvchilar uchun")
BALL = {}
for _n in range(1, 66):
    if _n <= 8:
        BALL[_n] = 1
    elif _n <= 32:
        BALL[_n] = 2
    elif _n <= 50:
        BALL[_n] = 3
    elif _n <= 56:
        BALL[_n] = 2
    elif _n <= 59:
        BALL[_n] = 3
    elif _n in (63, 64):
        BALL[_n] = 5
    else:
        BALL[_n] = 4

G = "^\\circ"
YECHIMLAR = {
 1: (["$40" + G + "$ va $\\alpha$ --- mos burchaklar, shuning uchun "
      "$\\alpha=40" + G + "$.",
      "$\\beta$ va $\\alpha$ qo'shni burchaklar: "
      "$\\beta=180" + G + "-40" + G + "=140" + G + "$."],
     "$\\alpha=40" + G + "$, $\\beta=140" + G + "$"),
 2: (["$4x$ va $2x+20" + G + "$ --- ichki almashinuvchi burchaklar: "
      "$4x=2x+20" + G + "$.",
      "$2x=20" + G + "$, ya'ni $x=10" + G + "$ va $4x=40" + G + "$.",
      "$\\beta=180" + G + "-40" + G + "=140" + G + "$."],
     "$\\beta=140" + G + "$"),
 3: (["$2x$ va $\\alpha$ --- mos burchaklar: $\\alpha=2x$.",
      "$\\alpha$ va $4x$ qo'shni: $2x+4x=180" + G + "$, $x=30" + G + "$.",
      "$\\alpha=2\\cdot 30" + G + "=60" + G + "$."],
     "$\\alpha=60" + G + "$"),
 4: (["$3x$ va $\\alpha$ --- mos burchaklar: $\\alpha=3x$.",
      "$\\alpha$ va $5x-20" + G + "$ qo'shni: "
      "$3x+5x-20" + G + "=180" + G + "$.",
      "$8x=200" + G + "$, $x=25" + G + "$, $\\alpha=75" + G + "$."],
     "$\\alpha=75" + G + "$"),
 5: (["$4x$ va $3x+15" + G + "$ --- ichki almashinuvchi burchaklar: "
      "$4x=3x+15" + G + "$, $x=15" + G + "$.",
      "$4x=60" + G + "$, $\\alpha$ unga qo'shni: "
      "$\\alpha=180" + G + "-60" + G + "=120" + G + "$."],
     "$\\alpha=120" + G + "$"),
 6: (["$\\alpha$ va $50" + G + "$ --- ichki bir tomonli burchaklar: "
      "$\\alpha=180" + G + "-50" + G + "=130" + G + "$.",
      "$\\beta$ va $50" + G + "$ --- ichki almashinuvchi burchaklar: "
      "$\\beta=50" + G + "$."],
     "$\\alpha=130" + G + "$, $\\beta=50" + G + "$"),
 7: (["$4x+10" + G + "$ va $x+20" + G + "$ --- ichki bir tomonli "
      "burchaklar, yig'indisi $180" + G + "$.",
      "$5x+30" + G + "=180" + G + "$, $5x=150" + G + "$, $x=30" + G + "$."],
     "$x=30" + G + "$"),
 8: (["$4x+10" + G + "$ va $2x+20" + G + "$ --- ichki bir tomonli "
      "burchaklar: $6x+30" + G + "=180" + G + "$, $x=25" + G + "$.",
      "$4x+10" + G + "=110" + G + "$, $\\beta$ unga qo'shni: "
      "$\\beta=70" + G + "$."],
     "$\\beta=70" + G + "$"),
 9: (["$l\\parallel AB$, $\\alpha$ va $\\angle B$ --- ichki almashinuvchi: "
      "$\\alpha=50" + G + "$.",
      "$\\beta$ va $\\angle A$ --- ichki almashinuvchi: $\\beta=30" + G + "$.",
      "$\\alpha-\\beta=50" + G + "-30" + G + "=20" + G + "$."],
     "$20" + G + "$"),
 10: (["$\\alpha=\\angle B=60" + G + "$, $\\beta=\\angle A=40" + G + "$ "
       "(ichki almashinuvchi burchaklar).",
       "$2\\alpha+\\beta=120" + G + "+40" + G + "=160" + G + "$."],
      "$160" + G + "$"),
 11: (["$\\alpha=\\angle B=2x+10" + G + "$, $\\beta=\\angle A=x+10" + G + "$.",
       "$2\\alpha=3\\beta$: $2(2x+10" + G + ")=3(x+10" + G + ")$.",
       "$4x+20" + G + "=3x+30" + G + "$, $x=10" + G + "$."],
      "$x=10" + G + "$"),
 12: (["$C$ dagi chap burchak $x+20" + G + "$ va $\\angle A=2x-10" + G + "$ "
       "--- ichki almashinuvchi: $x+20" + G + "=2x-10" + G + "$.",
       "$x=30" + G + "$.",
       "$\\alpha=\\angle B=x+40" + G + "=70" + G + "$."],
      "$\\alpha=70" + G + "$"),
 13: (["Yuqoridagi burchak ikkita teng $\\alpha$ ga bo'lingan, shuning "
       "uchun to'liq burchak $2\\alpha$.",
       "$2\\alpha$ va $64" + G + "$ --- ichki almashinuvchi burchaklar: "
       "$2\\alpha=64" + G + "$.",
       "$\\alpha=32" + G + "$."],
      "$\\alpha=32" + G + "$"),
 14: (["$50" + G + "$ va quyi uchdagi to'liq burchak --- ichki "
       "almashinuvchi: to'liq burchak $50" + G + "$.",
       "U ikkita teng qismga bo'lingan: $\\alpha=50" + G + ":2=25" + G + "$."],
      "$\\alpha=25" + G + "$"),
 15: (["Yuqoridagi to'liq burchak $2x$, u $3x-20" + G + "$ ga "
       "almashinuvchi: $2x=3x-20" + G + "$.",
       "$x=20" + G + "$."],
      "$x=20" + G + "$"),
 16: (["Quyidagi to'liq burchak $2(x+20" + G + ")$, u $4x$ ga "
       "almashinuvchi: $4x=2x+40" + G + "$.",
       "$2x=40" + G + "$, $x=20" + G + "$."],
      "$x=20" + G + "$"),
 17: (["$d_1$ bilan kesma orasidagi burchak $40" + G + "$, ikkinchi "
       "burchak ham unga teng: to'liq burchak $80" + G + "$.",
       "$\\alpha$ va $80" + G + "$ --- ichki bir tomonli: "
       "$\\alpha=180" + G + "-80" + G + "=100" + G + "$."],
      "$\\alpha=100" + G + "$"),
 18: (["$30" + G + "$ ichki almashinuvchi bo'yicha yuqoridagi birinchi "
       "burchakka teng, ikkinchisi ham $30" + G + "$: to'liq $60" + G + "$.",
       "$\\alpha=180" + G + "-60" + G + "=120" + G + "$."],
      "$\\alpha=120" + G + "$"),
 19: (["$x+10" + G + "$ va $2x-10" + G + "$ --- ichki almashinuvchi: "
       "$x+10" + G + "=2x-10" + G + "$, $x=20" + G + "$.",
       "Har bir burchak $30" + G + "$, to'liq burchak $60" + G + "$.",
       "$\\alpha=180" + G + "-60" + G + "=120" + G + "$."],
      "$\\alpha=120" + G + "$"),
 20: (["$2x+20" + G + "$ va $60" + G + "$ --- ichki almashinuvchi: "
       "$2x+20" + G + "=60" + G + "$, $x=20" + G + "$.",
       "To'liq burchak $2\\cdot 60" + G + "=120" + G + "$, "
       "$\\alpha=180" + G + "-120" + G + "=60" + G + "$.",
       "$\\alpha+x=60" + G + "+20" + G + "=80" + G + "$."],
      "$80" + G + "$"),
 21: (["Uchdan parallel yordamchi chiziq o'tkazilsa, o'rtadagi burchak "
       "ikki chekka burchak yig'indisiga teng.",
       "$\\alpha=40" + G + "+20" + G + "=60" + G + "$."],
      "$\\alpha=60" + G + "$"),
 22: (["$80" + G + "=50" + G + "+\\alpha$.",
       "$\\alpha=30" + G + "$."],
      "$\\alpha=30" + G + "$"),
 23: (["$70" + G + "=(x+20" + G + ")+(x+10" + G + ")$.",
       "$2x=40" + G + "$, $x=20" + G + "$."],
      "$x=20" + G + "$"),
 24: (["$80" + G + "+2x=(x+50" + G + ")+60" + G + "$.",
       "$2x-x=110" + G + "-80" + G + "$, $x=30" + G + "$."],
      "$x=30" + G + "$"),
 25: (["$4x+20" + G + "=(2x+10" + G + ")+(x+40" + G + ")$.",
       "$4x+20" + G + "=3x+50" + G + "$, $x=30" + G + "$."],
      "$x=30" + G + "$"),
 26: (["$100" + G + "$ va yuqoridagi birinchi burchak --- ichki bir "
       "tomonli: birinchi burchak $180" + G + "-100" + G + "=80" + G + "$.",
       "Ikkinchisi ham $80" + G + "$, to'liq burchak $160" + G + "$.",
       "$\\alpha=180" + G + "-160" + G + "=20" + G + "$."],
      "$\\alpha=20" + G + "$"),
 27: (["$60" + G + "$ bo'yicha to'liq burchak "
       "$180" + G + "-60" + G + "=120" + G + "$.",
       "Uning yarmi $60" + G + "$, $\\alpha$ unga ichki bir tomonli: "
       "$\\alpha=180" + G + "-60" + G + "=120" + G + "$."],
      "$\\alpha=120" + G + "$"),
 28: (["Yuqoridagi har bir burchak $x$, to'liq burchak $2x$.",
       "$x-30" + G + "$ va $2x$ --- ichki bir tomonli: "
       "$x-30" + G + "=180" + G + "-2x$.",
       "$3x=210" + G + "$, $x=70" + G + "$."],
      "$x=70" + G + "$"),
 29: (["To'liq burchak $2(x+20" + G + ")$, quyidagi burchak bilan ichki "
       "bir tomonli: $x+5" + G + "=180" + G + "-2(x+20" + G + ")$.",
       "$3x=135" + G + "$, $x=45" + G + "$.",
       "$\\alpha=180" + G + "-(x+20" + G + ")=180" + G + "-65" + G
       + "=115" + G + "$."],
      "$\\alpha=115" + G + "$"),
 30: (["Ikki bukilishli siniq chiziqda uch burchak yig'indisi "
       "$360" + G + "$.",
       "$120" + G + "+\\alpha+100" + G + "=360" + G + "$, "
       "$\\alpha=140" + G + "$."],
      "$\\alpha=140" + G + "$"),
 31: (["$(x+60" + G + ")+(x+30" + G + ")+120" + G + "=360" + G + "$.",
       "$2x=150" + G + "$, $x=75" + G + "$."],
      "$x=75" + G + "$"),
 32: (["$2x+(x+10" + G + ")+(3x-10" + G + ")=360" + G + "$.",
       "$6x=360" + G + "$, $x=60" + G + "$."],
      "$x=60" + G + "$"),
 33: (["Cho'qqi burchagi: $\\alpha=\\alpha_1+\\alpha_2-180" + G + "$.",
       "$\\alpha=100" + G + "+120" + G + "-180" + G + "=40" + G + "$."],
      "$\\alpha=40" + G + "$"),
 34: (["$50" + G + "=110" + G + "+\\alpha-180" + G + "$.",
       "$\\alpha=120" + G + "$."],
      "$\\alpha=120" + G + "$"),
 35: (["$60" + G + "=\\beta+140" + G + "-180" + G + "$.",
       "$\\beta=100" + G + "$."],
      "$\\beta=100" + G + "$"),
 36: (["$50" + G + "=(70" + G + "+x)+(x+80" + G + ")-180" + G + "$.",
       "$50" + G + "=2x-30" + G + "$, $x=40" + G + "$."],
      "$x=40" + G + "$"),
 37: (["$50" + G + "=(x+60" + G + ")+(x+80" + G + ")-180" + G + "$.",
       "$50" + G + "=2x-40" + G + "$, $x=45" + G + "$."],
      "$x=45" + G + "$"),
 38: (["Pog'onasimon siniq chiziqda: "
       "$\\alpha=180" + G + "+\\alpha_{\\text{yuq}}-\\alpha_{\\text{quyi}}$.",
       "$\\alpha=180" + G + "+120" + G + "-140" + G + "=160" + G + "$."],
      "$a=160" + G + "$"),
 39: (["$130" + G + "=180" + G + "+100" + G + "-\\alpha$.",
       "$\\alpha=150" + G + "$."],
      "$\\alpha=150" + G + "$"),
 40: (["$150" + G + "=180" + G + "+\\alpha-130" + G + "$.",
       "$\\alpha=100" + G + "$."],
      "$\\alpha=100" + G + "$"),
 41: (["$2x+30" + G + "=180" + G + "+(x+20" + G + ")-(x+50" + G + ")$.",
       "$2x+30" + G + "=150" + G + "$, $x=60" + G + "$."],
      "$x=60" + G + "$"),
 42: (["$2x+10" + G + "=180" + G + "+(x+20" + G + ")-120" + G + "$.",
       "$2x+10" + G + "=x+80" + G + "$, $x=70" + G + "$."],
      "$x=70" + G + "$"),
 43: (["Yuqoridagi teng burchaklarning har biri $t$ bo'lsin.",
       "Uzun siniq chiziq uchun: $70" + G + "=2t+30" + G + "$, "
       "$t=20" + G + "$.",
       "$\\alpha=t+30" + G + "=50" + G + "$."],
      "$\\alpha=50" + G + "$"),
 44: (["Yuqoridagi teng burchaklarning har biri $t$ bo'lsin.",
       "$80" + G + "=2t+\\alpha$ va $50" + G + "=t+\\alpha$.",
       "Ayirsak $30" + G + "=t$, demak $\\alpha=50" + G + "-30" + G
       + "=20" + G + "$."],
      "$\\alpha=20" + G + "$"),
 45: (["Yuqoridagi ikki burchak teng, har biri $20" + G + "$, "
       "birgalikda $40" + G + "$.",
       "$90" + G + "=40" + G + "+p$, bunda $p$ --- quyidagi burchak: "
       "$p=50" + G + "$.",
       "$\\alpha=20" + G + "+50" + G + "=70" + G + "$."],
      "$\\alpha=70" + G + "$"),
 46: (["$\\dfrac{x}{y}=\\dfrac{1}{2}$, ya'ni $y=2x$.",
       "$75" + G + "=2y+x=4x+x=5x$, demak $x=15" + G + "$, "
       "$y=30" + G + "$.",
       "$\\alpha=y+x=45" + G + "$."],
      "$\\alpha=45" + G + "$"),
 47: (["Parallel bo'lsa, bu burchaklar yig'indisi $180" + G + "$ bo'lishi "
       "kerak edi.",
       "$135" + G + "+35" + G + "=170" + G + "\\ne 180" + G + "$."],
      "Yo'q"),
 48: (["$b$ dagi $120" + G + "$ ga qarama-qarshi tomondagi burchak "
       "$60" + G + "$, $c$ dagi burchak ham $60" + G + "$ --- mos "
       "burchaklar teng.",
       "$a$ dagi burchak $50" + G + "$, u $60" + G + "$ ga teng emas."],
      "$b$ va $c$"),
 49: (["$m_3$ kesuvchi uchun $l_1$ dagi $110" + G + "$ ning mos "
       "burchagi $70" + G + "$, $l_2$ dagi burchak ham $70" + G + "$.",
       "$l_3$ kesuvchi uchun $m_1$ dagi $80" + G + "$ va $m_3$ dagi "
       "$100" + G + "$ ning mos burchagi $80" + G + "$ --- teng.",
       "$m_2$ dagi $80" + G + "$ boshqa tomonda o'lchangan, shuning uchun "
       "$m_2$ hech biriga parallel emas."],
      "$l_1$ va $l_2$; $m_1$ va $m_3$"),
 50: (["$m_2$ kesuvchi uchun $l_2$ dagi $110" + G + "$ va $l_3$ dagi "
       "$70" + G + "$ ning qo'shnisi $110" + G + "$ --- teng.",
       "$l_3$ kesuvchi uchun $m_1$ va $m_2$ dagi burchaklar $70" + G + "$ "
       "va $70" + G + "$ --- mos burchaklar teng.",
       "Qolgan juftlarda burchaklar mos kelmaydi."],
      "$l_2$ va $l_3$; $m_1$ va $m_2$"),
 51: (["Ichki almashinuvchi burchaklar teng, demak ikkalasi ham bir xil.",
       "$84" + G + ":2=42" + G + "$."],
      "$42" + G + "$ va $42" + G + "$"),
 52: (["Ichki almashinuvchi burchaklar teng: $96" + G + ":2=48" + G + "$."],
      "$48" + G + "$ va $48" + G + "$"),
 53: (["Ichki bir tomonli burchaklar yig'indisi $180" + G + "$, "
       "ayirmasi $80" + G + "$.",
       "Kattasi $=(180" + G + "+80" + G + "):2=130" + G + "$."],
      "$130" + G + "$"),
 54: (["Kattasi $=(180" + G + "+100" + G + "):2=140" + G + "$."],
      "$140" + G + "$"),
 55: (["Burchaklar $2k$ va $7k$ bo'lsin: $2k+7k=180" + G + "$.",
       "$k=20" + G + "$, kichigi $2k=40" + G + "$."],
      "$40" + G + "$"),
 56: (["Burchaklar $4k$ va $5k$: $9k=180" + G + "$, $k=20" + G + "$.",
       "Kichigi $4k=80" + G + "$."],
      "$80" + G + "$"),
 57: (["$a\\parallel b$ bo'lgani uchun $BD$ va $CD$ kesmalar $b$ bilan "
       "hosil qilgan burchaklar $80" + G + "$ va $35" + G + "$ ga teng "
       "(ichki almashinuvchi).",
       "$\\angle BDC=80" + G + "-35" + G + "=45" + G + "$."],
      "$45" + G + "$"),
 58: (["$\\angle BDC=70" + G + "-45" + G + "=25" + G + "$."],
      "$25" + G + "$"),
 59: (["$\\angle ADC=\\angle BAD=60" + G + "$ (ichki almashinuvchi).",
       "$\\angle BAC=\\angle BAD+\\angle CAD=60" + G + "+20" + G
       + "=80" + G + "$.",
       "$\\angle ACD=180" + G + "-80" + G + "=100" + G + "$."],
      "$\\angle ACD=100" + G + "$, $\\angle ADC=60" + G + "$"),
 60: (["$\\angle BAD=\\angle BAC-\\angle CAD=120" + G + "-80" + G
       + "=40" + G + "$, demak $\\angle ADC=40" + G + "$.",
       "$\\angle ACD=180" + G + "-\\angle BAC=180" + G + "-120" + G
       + "=60" + G + "$."],
      "$\\angle ACD=60" + G + "$, $\\angle ADC=40" + G + "$"),
 61: (["$\\angle BAD=\\angle ADC=30" + G + "$ (ichki almashinuvchi).",
       "$AD$ bissektrisa, shuning uchun "
       "$\\angle BAC=2\\cdot 30" + G + "=60" + G + "$.",
       "$\\angle ACD=180" + G + "-60" + G + "=120" + G + "$."],
      "$120" + G + "$"),
 62: (["$\\angle BAD=\\angle ADC=50" + G + "$, "
       "$\\angle BAC=100" + G + "$.",
       "$\\angle ACD=180" + G + "-100" + G + "=80" + G + "$."],
      "$80" + G + "$"),
 63: (["$\\angle ABD=\\angle BDC=20" + G + "$ (ichki almashinuvchi).",
       "$BD$ bissektrisa: $\\angle ABC=40" + G + "$.",
       "$ABC$ uchburchakda "
       "$\\angle ACB=180" + G + "-75" + G + "-40" + G + "=65" + G + "$."],
      "$65" + G + "$"),
 64: (["$\\angle ABD=\\angle BDC=25" + G + "$, "
       "$\\angle ABC=50" + G + "$.",
       "$\\angle ACB=180" + G + "-70" + G + "-50" + G + "=60" + G + "$."],
      "$60" + G + "$"),
 65: (["Burchaklar shunday joylashishi mumkinki, bir chiziqda "
       "$70" + G + "$ lar kesuvchining bir tomonida, ikkinchisida esa "
       "boshqa tomonida bo'ladi.",
       "U holda mos burchaklar teng bo'lmaydi, demak parallellik kelib "
       "chiqmaydi."],
      "Yo'q"),
}


def asldan_oqi():
    """Ko'chirmadan (raqam, matn, chizma) larni oladi."""
    s = ASL.read_text(encoding="utf-8")
    s = s.split("EXCEL MUNDARIJASINI")[0]
    natija = []
    for m in re.finditer(
            r"\\masala\{(\d+)\}(.*?)(?=\\masala\{|\\end\{multicols\}|\Z)",
            s, re.S):
        n = int(m.group(1))
        tana = m.group(2)
        chizma = None
        c = re.search(
            r"\\chizma\{(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})\}",
            tana, re.S)
        if c is None:
            c = re.search(r"\\chizma\{(\\par[A-Za-z]+(?:\{[^{}]*\})+)\}", tana)
        if c:
            chizma = c.group(1).strip()
            tana = tana[:c.start()]
        # Faqat HAQIQIY izohlar kesiladi: ekranlangan `\%` qolsin.
        tana = re.sub(r"(?<!\\)%.*", "", tana)
        tana = re.sub(r"\{\\color\{brand\}.*", "", tana, flags=re.S)
        tana = re.sub(r"\\vspace\{[^}]*\}", "", tana)
        natija.append((n, " ".join(tana.split()), chizma))
    return natija


def yoz(baza=BAZA, tekshir=False) -> dict:
    misollar = asldan_oqi()
    yoq = [n for n, *_ in misollar if n not in YECHIMLAR]
    if yoq:
        raise SystemExit(f"XATO: yechimi yo'q masalalar: {yoq}")
    yoq = [n for n, *_ in misollar if n not in USUL]
    if yoq:
        raise SystemExit(f"XATO: usuli yo'q masalalar: {yoq}")

    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT id, "order", topic_id, section_no FROM method_types '
            "WHERE subtopic_id=?", (SUBTOPIC,))}
        yol = YECHIM
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 232, "yechimlar": {}})

        qoshildi = yangilandi = 0
        for n, matn, chizma in misollar:
            u = usullar[USUL[n]]
            tana = matn + ("\n\\shakl{%s}" % chizma if chizma else "")
            kalit = "idcgeo-b2-kitob-%02d" % n
            qadam, javob = YECHIMLAR[n]
            ball = BALL[n]
            maydon = (MANBA_NOM, KITOB, "kitob", n, ball, DARAJA[ball],
                      javob, qadam[-1], matn, tana,
                      "tikz" if chizma else "none",
                      u["section_no"], u["topic_id"], SUBTOPIC, u["id"],
                      "IDC Geometriya, 2-bob, %d-masala" % n)
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            if tekshir:
                yangilandi += 1 if bor else 0
                qoshildi += 0 if bor else 1
                continue
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, source_number=?, difficulty_ball=?, "
                    "difficulty_level=?, answer_key=?, answer_explanation=?, "
                    "stem_text=?, latex_body=?, figure_kind=?, section_no=?, "
                    "topic_id=?, subtopic_id=?, method_type_id=?, source_ref=? "
                    "WHERE id=?", maydon + (bor["id"],))
                yech["yechimlar"][str(bor["id"])] = qadam
                yangilandi += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_book, source_kind, source_number,
                 difficulty_ball, difficulty_level, answer_key,
                 answer_explanation, stem_text, latex_body, figure_kind,
                 section_no, topic_id, subtopic_id, method_type_id, source_ref,
                 source_page, options_json, qc_visual, qc_answer, qc_classify,
                 status, created_at, dedup_key, priority, used_count,
                 classify_reason)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                        0, NULL, 'pass','pass','pass','qc_passed',
                        datetime('now'), ?, 2, 0, 'IDC 2-bob, kitob tartibi')""",
                maydon + (kalit,))
            yech["yechimlar"][str(cur.lastrowid)] = qadam
            qoshildi += 1

        # Eski, chizmasi so'z bilan tasvirlangan qatorlar hujjatga tushmasin.
        eski = [r["id"] for r in db.execute(
            "SELECT q.id FROM question_bank_v2 q "
            "JOIN method_types m ON q.method_type_id = m.id "
            "WHERE m.subtopic_id=? AND q.source_book=? AND q.source_page "
            "BETWEEN 12 AND 20 AND q.status='qc_passed' "
            "AND (q.dedup_key IS NULL OR q.dedup_key NOT LIKE 'idcgeo-b2-%')",
            (SUBTOPIC, KITOB))]
        if not tekshir:
            for i in eski:
                db.execute("UPDATE question_bank_v2 SET status=? WHERE id=?",
                           ("superseded_kitob", i))
            db.commit()
            yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1),
                           "utf-8")
        return {"jami": len(misollar), "qoshildi": qoshildi,
                "yangilandi": yangilandi, "eskisi": len(eski),
                "chizmali": sum(1 for m in misollar if m[2])}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="IDC 2-bob, kitob tartibida")
    p.add_argument("--db", default=str(BAZA))
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()
    if not a.tekshir:
        zaxira = BAZA.with_name("ai_ustoz_backup_"
                                + datetime.now().strftime("%Y%m%d_%H%M")
                                + "_b2kitob.db")
        shutil.copyfile(BAZA, zaxira)
        print("Baza zaxirasi:", zaxira.name)
    n = yoz(a.db, a.tekshir)
    print(f"Masalalar: {n['jami']} (chizmali: {n['chizmali']})")
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"eski qator chetlatildi: {n['eskisi']}")


if __name__ == "__main__":
    main()
