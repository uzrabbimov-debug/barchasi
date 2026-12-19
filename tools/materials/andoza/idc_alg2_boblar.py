# -*- coding: utf-8 -*-
"""IDC "2-kitob" (algebra) mavzulari — yagona reyestr.

`idc_alg_boblar.py` ning ukasi. Farqlari:

  1. Skanda betlar YETISHMAYDI degan muammo yo'q: `IDC 2.pdf` da
     PDF beti = KITOB beti (surilish 0). Shu sabab `pdf_bosh`
     shunchaki `bet_bosh` ga teng, lekin maydon saqlanadi — keyingi
     mavzularda surilish paydo bo'lsa shu yerga yoziladi.
  2. Har mavzu OXIRIDA javob kaliti bor (IDC-1 ning 27-mavzusidagi
     kabi kalitsiz mavzu topilmadi).

Betlar KITOB raqamlari bo'yicha.
"""
from __future__ import annotations

from dataclasses import dataclass

from idc_alg_boblar import lotin  # noqa: E402  (bir xil slug qoidasi)

KITOB = "IDC-2"


@dataclass(frozen=True)
class Mavzu:
    raqam: int
    nom: str
    bet_bosh: int
    bet_oxir: int
    pdf_bosh: int
    savol: int
    topic: int | None
    qismlar: tuple = ()
    manba_yoq: tuple = ()
    # ── BO'LINGAN MAVZU ───────────────────────────────────────────
    # `idc_alg_boblar.Mavzu` dagi bilan bir xil mexanizm. Kitobning
    # bitta mavzusi bazadagi BIR NECHTA mavzuga tegishli bo'lsa, u
    # bir nechta QO'LLANMA hujjatiga bo'linadi. Ko'chirma BITTA
    # bo'lib qoladi (kitobga sodiq), hujjatlar esa uning
    # bo'laklarini oladi.
    kod: str = ""           # hujjat kodi, masalan "15a"; bo'sh —
                            # raqamning o'zi
    asl: int = 0            # ko'chirma qaysi mavzuniki; 0 — o'zi
    qamrov: tuple = ()      # shu hujjatga kiradigan masala raqamlari;
                            # bo'sh — 1..savol (butun mavzu)

    @property
    def terilishi(self) -> int:
        if self.qamrov:
            return len(set(self.qamrov) - set(self.manba_yoq))
        return self.savol - len(self.manba_yoq)

    @property
    def kochirma(self) -> str:
        return "IDC2_alg_%d-mavzu_asl.tex" % (self.asl or self.raqam)

    # ── qo'llanma generatori kutadigan maydonlar ──
    # (`idc_alg_boblar.Mavzu` bilan bir xil nomlar.)

    @property
    def belgi(self) -> str:
        return self.kod or str(self.raqam)

    @property
    def reja_moduli(self) -> str:
        return "idc_alg2_bob%s_qollanma" % (self.kod or self.raqam)

    @property
    def tayyormi(self) -> bool:
        return self.savol > 0

    def fayl_asosi(self) -> str:
        return "IDC-2_%s-mavzu_%s" % (
            self.kod or "%02d" % self.raqam, lotin(self.nom))


# Mundarija — kitobning 3-betidan (26 mavzu, 4--383-bet).
# `savol = 0` — hali ko'chirilmagan mavzu.
MAVZULAR = {(m.kod or m.raqam): m for m in [
    Mavzu(1, "Ikkinchi va yuqori darajali tenglamalar sistemasi",
          4, 18, 4, 110, 191, (69, 70)),
    Mavzu(2, "Ko'phadlar", 20, 32, 20, 110, 182, (42, 43, 44)),
    Mavzu(3, "Kvadrat funksiya", 34, 48, 34, 110, 207,
          (103, 104, 105)),
    Mavzu(4, "Ratsional tengsizliklar(1-qism)", 50, 63, 50, 112, 199,
          (88, 89)),
    Mavzu(5, "Ratsional tengsizliklar (2-qism)", 64, 75, 64, 90, 199,
          (88, 89)),
    Mavzu(6, "Modulli ifodalar va tenglamalar", 76, 89, 76, 120, 192,
          (71, 72, 73)),
    Mavzu(7, "Modulli tengsizliklar", 90, 102, 90, 100, 200,
          (90, 91)),
    Mavzu(8, "Ratsional ko'rsatkichli daraja va uning xossalari",
          103, 117, 103, 130, 180, (36, 37, 38)),
    Mavzu(9, "Irratsional tenglamalar", 118, 129, 118, 111, 193,
          (74, 75)),
    Mavzu(10, "Irratsional tengsizliklar", 132, 142, 132, 105,
          201, (92,)),
    Mavzu(11, "Arifmetik progressiya", 146, 158, 146, 127,
          211, (112, 113)),
    Mavzu(12, "Arifmetik progressiya yig'indisi", 162, 174, 162,
          121, 212, (114, 115)),
    Mavzu(13, "Geometrik progressiya", 177, 191, 177, 125,
          213, (116, 117)),
    Mavzu(14, "Matnli masalalar (1-qism)", 195, 206, 195, 100,
          178, (29, 30, 31, 32)),
    # 15-mavzu QO'LLANMADA UCHGA BO'LINADI. Sabab: kitobning bu
    # mavzusi bazadagi uchta boshqa-boshqa mavzuga tegishli
    # (harakat / ish / aralashma). Ko'chirma BITTA — kitobga
    # sodiq; hujjatlar uning bo'laklarini oladi. Yangi node
    # YARATILMADI (§6). IDC-1 ning 10-mavzusidagi qaror bilan
    # bir xil yondashuv.
    Mavzu(15, "Matnli masalalar. Harakat", 209, 224, 209, 101,
          262, (221, 222), (), "15a", 15,
          tuple(range(1, 46)) + tuple(range(93, 99))),
    Mavzu(15, "Matnli masalalar. Ish va unumdorlik", 209, 224, 209,
          101, 263, (223, 224), (), "15b", 15,
          tuple(range(46, 64)) + (91, 92, 99, 100, 101)),
    Mavzu(15, "Matnli masalalar. Aralashma va qotishma", 209, 224,
          209, 101, 264, (225, 226), (), "15c", 15,
          tuple(range(64, 91))),
    # 16-mavzu QO'LLANMADA IKKIGA BO'LINADI. Sabab: kitobning
    # bu mavzusi bazadagi ikkita boshqa-boshqa mavzuga tegishli
    # (funksiya xossalari / kompozitsiya va funksional
    # tenglamalar). Ko'chirma BITTA --- kitobga sodiq. Yangi
    # node YARATILMADI (§6).
    Mavzu(16, "Funksiya. Tushuncha va xossalari", 228, 240, 228,
          120, 205, (98, 99, 100), (), "16a", 16,
          tuple(range(31, 66)) + tuple(range(68, 86))
          + (117, 118)),
    Mavzu(16, "Funksiyalar kompozitsiyasi va funksional "
          "tenglamalar", 228, 240, 228, 120, 209, (108, 109),
          (), "16b", 16,
          tuple(range(1, 31)) + (66, 67) + tuple(range(86, 117))
          + (119, 120)),
    # ── quyidagilari hali ko'chirilmagan ──
    Mavzu(17, "Funksiya sohasi va grafigi", 243, 255, 243,
          110, 205, (98, 100), (), "17a", 17,
          tuple(range(1, 71)) + (103, 104)
          + tuple(range(105, 111))),
    Mavzu(17, "Teskari funksiya", 243, 255, 243, 110, 100,
          (106, 107), (), "17b", 17,
          tuple(range(71, 103))),
    Mavzu(18, "Funksiya (3-qism)", 260, 272, 260, 0, None),
    Mavzu(19, "Ko'rsatkichli tenglama", 273, 287, 273, 0, None),
    Mavzu(20, "Ko'rsatkichli tenglama (2-qism)", 288, 299, 288, 0,
          None),
    Mavzu(21, "Ko'rsatkichli tengsizliklar", 300, 311, 300, 0, None),
    Mavzu(22, "Logarifmlar: hisoblashga doir masalalar", 312, 325,
          312, 0, None),
    Mavzu(23, "Logarifmik shakl almashtirish", 326, 340, 326, 0,
          None),
    Mavzu(24, "Logarifmik funksiya va uning xossalari", 341, 352,
          341, 0, None),
    Mavzu(25, "Logarifmik tenglamalar", 353, 369, 353, 0, None),
    Mavzu(26, "Logarifmik tengsizliklar", 370, 383, 370, 0, None),
]}


def baza_topic(con, reja_topic: int, qismlar: tuple = ()) -> int | None:
    """IDC-1 dagi bilan bir xil: qism mavzu orqali haqiqiy topic."""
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
