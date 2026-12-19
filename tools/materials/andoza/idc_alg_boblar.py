# -*- coding: utf-8 -*-
"""IDC "1-kitob" (algebra) ning 29 mavzusi — yagona reyestr.

`idc_boblar.py` ning ukasi: u «Geometriya» kitobini yuritadi, bu esa
IDC to'plamining BIRINCHI kitobini. Ikkalasi bir xil ma'noni beradi,
lekin ikki muhim farq bor:

  1. Geometriyada bitta bob bitta qism mavzuga tushardi. Bu yerda esa
     bitta mavzu 3–4 ta qism mavzuni qoplaydi (baza tuzilmasi shunday).
     Shuning uchun `qismlar` — RO'YXAT.
  2. Skanda betlar YETISHMAYDI. Har mavzu javob kaliti va QR kod bilan
     tugaydi, undan keyingi BO'SH varaq skanga tushmagan. Shu sababli
     PDF beti bilan kitob beti orasidagi surilish mavzudan mavzuga
     o'sib boradi va uni formula bilan hisoblab bo'lmaydi — har mavzu
     uchun `pdf_bosh` ALOHIDA o'lchangan (mavzu sarlavhasi ko'ringan
     PDF beti). Mazmun yo'qolmagan: yo'q betlar bo'sh.

Betlar KITOB raqamlari bo'yicha.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

KITOB = "IDC-1"

# Fayl nomi slugi shu uzunlikdan kesiladi (so'z o'rtasidan emas).
NOM_UZUNLIK = 44


def lotin(nom: str, uzunlik: int = NOM_UZUNLIK) -> str:
    """Fayl nomi uchun xavfsiz lotin yozuvi (so'z o'rtasidan kesmaydi)."""
    for belgi in "'‘’`\"":
        nom = nom.replace(belgi, "")
    nom = unicodedata.normalize("NFKD", nom)
    nom = "".join(c for c in nom if not unicodedata.combining(c))
    natija = []
    for c in nom:
        natija.append(c if c.isalnum() else "-")
    slug = "-".join(x for x in "".join(natija).split("-") if x)
    if len(slug) <= uzunlik:
        return slug
    kesim = slug[:uzunlik]
    if "-" in kesim:
        kesim = kesim[:kesim.rindex("-")]
    return kesim


def baza_topic(con, reja_topic: int, qismlar: tuple = ()) -> int | None:
    """Bazadagi HAQIQIY mavzu id sini qaytaradi.

    Reyestrda va `materials/qoidalar/topic-*.tex` fayl nomlarida ESKI
    raqamlar (170, 171, ...) turadi. Bazada esa matematika mavzulari
    qayta raqamlangan: o'sha mavzular endi `ms01_*` kodli 62, 63, 64,
    ... qatorlar. Qism mavzu id lari O'ZGARMAGAN, shuning uchun
    haqiqiy mavzu ular orqali topiladi.

    Avval reyestrdagi raqam sinaladi: agar bazada o'sha id da qism
    mavzular bo'lsa, hech narsa o'zgarmaydi (eski bazalar bilan
    moslik). Aks holda birinchi qism mavzuning `topic_id` si olinadi.
    """
    r = con.execute(
        "SELECT 1 FROM subtopics WHERE topic_id = ? LIMIT 1",
        (reja_topic,)).fetchone()
    if r:
        return reja_topic
    if not qismlar:
        return None
    r = con.execute("SELECT topic_id FROM subtopics WHERE id = ?",
                    (qismlar[0],)).fetchone()
    return r[0] if r else None


@dataclass(frozen=True)
class Mavzu:
    raqam: int
    nom: str
    bet_bosh: int           # kitob beti
    bet_oxir: int           # kitob beti (javob kaliti shu yerda tugaydi)
    pdf_bosh: int           # mavzu sarlavhasi turgan PDF beti (o'lchangan)
    savol: int              # masalalar soni; 0 — hali ko'chirilmagan
    topic: int | None       # bazadagi mavzu id
    qismlar: tuple = ()     # bazadagi qism mavzu id lari, kitob tartibida
    # Kitobda RAQAMI bor, lekin SHARTI manbada yo'q masalalar (skanga
    # tushmagan bet, o'chgan matn). Ular to'qilmaydi -- workbookka
    # kirmaydi. MATH QA shu ro'yxatni hisobga oladi.
    manba_yoq: tuple = ()
    # ── BO'LINGAN MAVZU (10-mavzu) ────────────────────────────────
    # Kitobning bitta mavzusi bazadagi BIR NECHTA mavzuga tegishli
    # bo'lsa, u bir nechta QO'LLANMA hujjatiga bo'linadi. Ko'chirma
    # BITTA bo'lib qoladi (kitobga sodiq), hujjatlar esa uning
    # bo'laklarini oladi.
    kod: str = ""           # hujjat kodi, masalan "10a"; bo'sh — raqam
    asl: int = 0            # ko'chirma qaysi mavzuniki; 0 — o'zi
    qamrov: tuple = ()      # shu hujjatga kiradigan masala raqamlari;
                            # bo'sh — 1..savol (ya'ni butun mavzu)

    @property
    def terilishi(self) -> int:
        """Workbookda chiqishi KERAK bo'lgan masalalar soni."""
        if self.qamrov:
            return len(set(self.qamrov) - set(self.manba_yoq))
        return self.savol - len(self.manba_yoq)

    @property
    def kochirma(self) -> str:
        return "IDC_alg_%d-mavzu_asl.tex" % (self.asl or self.raqam)

    @property
    def belgi(self) -> str:
        """Hujjat belgisi sarlavha/futer uchun: "7" yoki "10a"."""
        return self.kod or str(self.raqam)

    @property
    def reja_moduli(self) -> str:
        return "idc_alg_bob%s_qollanma" % (self.kod or self.raqam)

    @property
    def tayyormi(self) -> bool:
        return self.savol > 0

    def fayl_asosi(self) -> str:
        return "IDC-1_%s-mavzu_%s" % (
            self.kod or "%02d" % self.raqam, lotin(self.nom))


# `pdf_bosh` — o'lchangan qiymatlar. 1–5-mavzular tekshirilgan;
# qolganlari mavzu boshiga qarab ko'chirish paytida aniqlanadi
# (0 = hali o'lchanmagan).
MAVZULAR = {(m.kod or m.raqam): m for m in [
    Mavzu(1, "Natural sonlar va ular ustida amallar", 4, 13, 3, 110,
          170, (1, 2, 3, 4)),
    Mavzu(2, "Bo'linish belgilari, tub va murakkab sonlar", 14, 21, 12, 105,
          171, (5, 6, 7, 8)),
    Mavzu(3, "Sonlarni tub ko'paytuvchilarga ajratish, EKUB va EKUK",
          23, 31, 20, 110, 172, (9, 10, 11, 12)),
    Mavzu(4, "Bo'linuvchanlik. Sonning natural bo'luvchilar soni va "
          "yig'indisi", 33, 40, 29, 100, 173, (13, 14, 15)),
    Mavzu(5, "Qoldiqli bo'lish. Oxirgi raqam", 42, 51, 37, 120,
          174, (16, 17, 18, 19)),
    Mavzu(6, "Oddiy kasrlar va ular ustida amallar", 57, 68, 51, 152,
          175, (20, 21, 22)),
    Mavzu(7, "O'nli kasrlar, davriy o'nli kasrlar. Haqiqiy sonlar ustida "
          "amallar", 70, 78, 63, 128, 176, (23, 24, 25)),
    Mavzu(8, "Ratsional sonlar va ular ustida amallar", 80, 87, 72, 105,
          177, (26, 27, 28)),
    Mavzu(9, "Nisbat, proporsiya, qism va foiz", 89, 99, 80, 120,
          178, (29, 30, 31, 32)),
    # 10-mavzu: KO'CHIRMA TAYYOR (116 masala, 49 chizma), lekin
    # TAKSONOMIYA BO'SHLIG'I bor. Bazadagi "1-kitob" qism mavzulari
    # 29--32 (9-mavzu) dan to'g'ridan-to'g'ri 33--35 (11-mavzu) ga
    # o'tadi -- geometrik shakllar uchun qism mavzu YO'Q, `topics`
    # dagi 168 "Geometrik shakllar (kirish)" esa bo'sh.
    # Mazmuni bo'yicha mos node lar BOR, lekin ular TO'RTTA turli
    # mavzuda: 128 (uchburchak yuzi), 131 (to'rtburchaklar),
    # 134 (aylana va doira), 141/142 (kub, parallelepiped, prizma).
    # `idc_alg_qollanma.yasa` bitta hujjatga BITTA mavzu kutadi,
    # shuning uchun qo'llanma yasashdan oldin QAROR kerak.
    # §6 bo'yicha yangi node YARATILMADI, §2 bo'yicha taxmin bilan
    # bitta mavzuga tiqilmadi. `savol=0` -- qo'llanma hali yasalmaydi.
    Mavzu(10, "Geometrik shakllar", 101, 114, 91, 0, None, (),
          tuple(range(68, 92))),
    # 10-mavzu QO'LLANMADA TO'RTGA BO'LINADI (foydalanuvchi qarori,
    # 2026-09-10). Sabab: kitobning bu mavzusi bazadagi to'rtta
    # boshqa-boshqa mavzuga tegishli. Ko'chirma BITTA — kitobga
    # sodiq; hujjatlar uning bo'laklarini oladi. Yangi node
    # YARATILMADI (§6).
    #   68--91 hech bir qamrovda yo'q: sharti manbada yo'q.
    Mavzu(10, "Geometrik shakllar. To'rtburchaklar", 101, 114, 91, 116,
          131, (169, 170), (), "10a", 10,
          tuple(range(1, 16)) + tuple(range(51, 56)) + (113, 114, 115, 116)),
    Mavzu(10, "Geometrik shakllar. Uchburchaklar", 101, 114, 91, 116,
          128, (161,), (), "10b", 10,
          tuple(range(16, 41))),
    Mavzu(10, "Geometrik shakllar. Aylana va doira", 101, 114, 91, 116,
          134, (175,), (), "10c", 10,
          tuple(range(41, 51)) + tuple(range(56, 68)) + (106, 107, 108)),
    Mavzu(10, "Geometrik shakllar. Fazoviy jismlar", 101, 114, 91, 116,
          141, (191,), (), "10d", 10,
          tuple(range(92, 106)) + tuple(range(109, 113))),
    Mavzu(11, "Daraja va uning xossalari, darajali ifodalar (1-qism)",
          120, 128, 107, 115, 179, (33, 34, 35)),
    Mavzu(12, "Daraja va uning xossalari, darajali ifodalar (2-qism)",
          130, 139, 116, 110, 179, (33, 34, 35)),
    Mavzu(13, "O'lchov birliklar. Birhadlar va algebraik ifodalar",
          141, 149, 126, 110, 181, (39, 40, 41)),
    Mavzu(14, "Ko'phadlar va ular ustida amallar", 151, 163, 135, 125,
          182, (42, 43, 44)),
    Mavzu(15, "Qisqa ko'paytirish formulalari (1-qism)", 165, 175, 148,
          134, 183, (45, 46, 47)),
    Mavzu(16, "Qisqa ko'paytirish formulalari (2-qism)", 177, 187, 159,
          115, 183, (45, 46, 47)),
    Mavzu(17, "Ko'paytuvchilarga ajratish (1-qism)", 189, 200, 170,
          115, 184, (48, 49, 50)),
    # 18--31-masalalar sharti kitobning 203-betida; u bet skanga
    # tushmagan.
    # Javobi kalitda bor, lekin shartsiz masala workbookka kirmaydi.
    Mavzu(18, "Ko'paytuvchilarga ajratish (2-qism)", 202, 214, 182,
          128, 184, (48, 49, 50), tuple(range(18, 32))),
    Mavzu(19, "Algebraik kasrlar (1-qism)", 216, 227, 194,
          110, 185, (51, 52, 53)),
    Mavzu(20, "Algebraik kasrlar (2-qism)", 229, 239, 206,
          85, 185, (51, 52, 53)),
    Mavzu(21, "Chiziqli tenglamalar", 245, 256, 221,
          120, 187, (59, 60)),
    Mavzu(22, "Chiziqli tenglamalar sistemasi", 258, 269, 233,
          102, 188, (61, 62)),
    Mavzu(23, "Tenglama va tenglamalar sistemasi orqali yechiladigan "
          "matnli masalalar", 271, 282, 245, 100, 188, (61,)),
    Mavzu(24, "Chiziqli tengsizlik va tengsizliklar sistemasi",
          284, 296, 257, 106, 198, (86, 87),
          (94, 95, 99, 100, 101, 102, 103)),
    Mavzu(25, "Chiziqli funksiya, uning grafigi va xossalari",
          297, 308, 269, 115, 206, (101, 102)),
    Mavzu(26, "Arifmetik kvadrat ildiz va uning xossalari",
          314, 328, 285, 142, 186, (54, 55, 56, 57, 58),
          tuple(range(1, 19))),
    Mavzu(27, "Ildizli ifodalar", 330, 341, 299, 118, 186,
          (54, 55, 56, 57),
          tuple(range(18, 30)) + tuple(range(89, 104))),
    Mavzu(28, "Kvadrat tenglama va uning ildizlari",
          348, 360, 312, 130, 189, (63, 64, 65)),
    Mavzu(29, "Viyet teoremasi", 362, 377, 325, 145, 189,
          (64, 65)),
]}

# Mavzular orasidagi takrorlash testlari — qo'llanmaga KIRMAYDI
# (ular mavzuga emas, bloklarga tegishli), lekin bet hisobi to'g'ri
# bo'lishi uchun reyestrda turadi.
TAKRORLASH = [
    ("1-5-mavzular", 53, 56),
    ("6-10-mavzular", 116, 119),
    ("11-20-mavzular", 241, 244),
    ("21-25-mavzular", 310, 313),
    ("26-27-mavzular", 344, 347),
    ("28-29-mavzular", 379, 382),
]
JAVOBLAR_BETI = 383
