# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining mavzulari — yagona reyestr.

`idc_alg_boblar.py` va `idc_alg2_boblar.py` ning ukasi; maydonlar
nomi bir xil, shuning uchun qo'llanma generatori o'zgarmaydi.

MANBA. Bu ALGEBRA kitoblaridan boshqa kitob: 160 betlik ochiq
javobli to'plam, 14 mavzu. Manba fayli 100 betlik skan, ya'ni
kitobning boshidan taxminan 100-betgacha. Shu sababli:

  * 1--8-mavzular TO'LIQ (kitob 3--91-bet), har birining oxirida
    javob kaliti bor;
  * 9-mavzu (Konus, 92--104) manbada TUGAMAGAN --- skan 100-betda
    uziladi va mavzu kaliti ham yo'q. `savol = 0` deb qoldirildi:
    kalitsiz masala HECH QACHON `SOURCE_VERIFIED` bo'lmaydi (§11,
    §12), shuning uchun u ko'chirilmaydi;
  * 10--14-mavzular manbada umuman yo'q.

SKAN. Varaqlar qo'lda suratga olingan (perspektiv, notekis
yorug'lik) va ba'zi varaq IKKI MARTA tushgan. Shu sababli
PDF beti = kitob beti deb faraz QILINMAYDI: har bet o'qilganda
undagi CHOP ETILGAN raqam yoziladi (`pdf_bosh` shu tekshiruvdan
keladi).

`topic` — nazariya fayllaridagi ESKI raqam
(`materials/qoidalar/topic-NNN-qism-K.tex`), `qismlar` esa
bazadagi qism mavzu (subtopic) id lari:

    kitob mavzusi              baza topic  nazariya  qismlar
    1  Fazoda to'g'ri chiziq       140        248     188,189,190
    2  Kub                         141        249     191,192
    3  To'g'ri burchakli par.      141        249     191,192
    4  To'g'ri parallelepiped      141        249     191,192
    5  Prizma                      142        250     193,194
    6  Piramida                    143        251     195,196
    7  Piramida hajmi va kesik     143        251     195,196
    8  Silindr                     144        252     197,198
    9  Konus                       145        253     199,200

2--4 va 6--7 bazada BITTA mavzuga tegishli. Yangi node
YARATILMADI (§6): har kitob mavzusi o'z hujjatini oladi, ular
bir xil `topic` ga ishora qiladi va farqi `usul` (method_type)
darajasida bo'ladi.

Betlar KITOB raqamlari bo'yicha.
"""
from __future__ import annotations

from dataclasses import dataclass

from idc_alg_boblar import lotin  # noqa: E402  (bir xil slug qoidasi)

KITOB = "STEREOMETRIYA"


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
    # ── BO'LINGAN MAVZU (algebra reyestrlaridagi bilan bir xil) ──
    kod: str = ""
    asl: int = 0
    qamrov: tuple = ()

    @property
    def terilishi(self) -> int:
        if self.qamrov:
            return len(set(self.qamrov) - set(self.manba_yoq))
        return self.savol - len(self.manba_yoq)

    @property
    def kochirma(self) -> str:
        return "STER_%d-mavzu_asl.tex" % (self.asl or self.raqam)

    @property
    def belgi(self) -> str:
        return self.kod or str(self.raqam)

    @property
    def reja_moduli(self) -> str:
        return "idc_ster_bob%s_qollanma" % (self.kod or self.raqam)

    @property
    def tayyormi(self) -> bool:
        return self.savol > 0

    def fayl_asosi(self) -> str:
        return "STER_%s-mavzu_%s" % (
            self.kod or "%02d" % self.raqam, lotin(self.nom))


def baza_topic(con, reja_topic: int, qismlar: tuple = ()) -> int | None:
    """Nazariya faylidagi eski raqamdan BAZADAGI topic ni topadi.

    `idc_alg_boblar.baza_topic` bilan bir xil mantiq: agar
    `reja_topic` ning o'zida qism mavzular bo'lsa, u baza topic;
    aks holda `qismlar[0]` qaysi topic ga tegishli bo'lsa — o'sha.
    """
    r = con.execute(
        "select count(*) from subtopics where topic_id=?",
        (reja_topic,)).fetchone()
    if r and r[0]:
        return reja_topic
    if not qismlar:
        return None
    r = con.execute("select topic_id from subtopics where id=?",
                    (qismlar[0],)).fetchone()
    return r[0] if r else None


# Mundarija — kitobning 1-betidan (14 mavzu, 3--160-bet).
# `savol = 0` — manbada yo'q yoki hali ko'chirilmagan mavzu.
MAVZULAR = {(m.kod or m.raqam): m for m in [
    Mavzu(1, "Fazoda to'g'ri chiziq va tekisliklar", 3, 16, 2,
          80, 248, (188, 189, 190)),
    Mavzu(2, "Kub", 17, 23, 17, 50, 249, (191, 192)),
    Mavzu(3, "To'g'ri burchakli parallelepiped", 24, 33, 24, 67,
          249, (191, 192)),
    Mavzu(4, "To'g'ri parallelepiped", 34, 43, 34, 56, 249,
          (191, 192)),
    Mavzu(5, "Prizma", 44, 56, 44, 81, 250, (193, 194)),
    Mavzu(6, "Piramida", 57, 68, 57, 75, 251, (195, 196)),
    Mavzu(7, "Piramida hajmi va kesik piramida", 69, 80, 69, 70,
          251, (195, 196)),
    Mavzu(8, "Silindr", 81, 91, 81, 60, 252, (197, 198)),
    # ── manbada TUGAMAGAN (skan 100-betda uziladi, kaliti yo'q) ──
    Mavzu(9, "Konus", 92, 104, 0, 0, 253, (199, 200)),
    # ── manbada UMUMAN YO'Q: 10--14-mavzular ──
    Mavzu(10, "Shar", 105, 113, 0, 0, None),
    Mavzu(11, "Jismlarning kombinatsiyalari: prizma va shar, "
          "prizma va silindr", 114, 124, 0, 0, None),
    Mavzu(12, "Jismlarning kombinatsiyalari: silindr va shar, "
          "konus va shar", 125, 134, 0, 0, None),
    Mavzu(13, "Jismlarning kombinatsiyalari: piramida va shar",
          135, 145, 0, 0, None),
    Mavzu(14, "Eng katta va eng kichik qiymat topishga oid "
          "geometrik masalalar", 146, 160, 0, 0, None),
]}
