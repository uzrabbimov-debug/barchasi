# -*- coding: utf-8 -*-
"""IDC "Geometriya" to'plamining 30 bobi -- yagona reyestr.

Har bob uchun: kitobdagi nomi, betlar, masalalar soni va Excel/baza
taksonomiyasidagi qism mavzu. Ko'chirma, import va sifat nazorati
skriptlari shu jadvaldan foydalanadi -- shunda bob raqamidan boshqa
hech narsani qo'lda kiritish kerak emas.

Betlar KITOB raqamlari bo'yicha (PDF indeksi emas). PDF ning
`bet - 1` indeksi kitobning shu betiga to'g'ri keladi (1-30-betlar
oralig'ida tekshirilgan).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Kitob yorlig'i — tarqatiladigan fayl nomiga shu tushadi. IDC to'plamida
# bir necha kitob bor (`IDC-1`, `IDC-2`, `IDC-3`, `IDC-geometriya`,
# `IDC-stereometriya`) va bob raqamlari ularda qaytadan boshlanadi:
# faqat raqamdan qaysi kitob ekani bilinmaydi. Kitob nomlari
# `tools/qbank/store.py` dagi SOURCE_BOOKS bilan bir xil ma'noni beradi.
# Bu reyestr hozircha faqat «Geometriya» kitobini yuritadi.
KITOB = "IDC-geometriya"

# Bob nomi slugi shu uzunlikdan kesiladi (so'z o'rtasidan emas).
# 44 -- reyestrdagi eng uzun bob nomi ("Uchburchak bissektrisasi va
# uning xossalari", 43 belgi) butun sig'adigan eng kichik qiymat.
# Chuqurroq papkaga (`fanlar/.../topic-.../qism-...`) qo'yiladigan
# bo'lsa, Windows ~260 belgi chegarasi uchun bu qiymat pasaytiriladi.
NOM_UZUNLIK = 44


def lotin(nom: str, uzunlik: int = NOM_UZUNLIK) -> str:
    """Fayl nomi uchun xavfsiz lotin yozuvi (so'z o'rtasidan kesmaydi)."""
    for belgi in "'‘’`\"":
        nom = nom.replace(belgi, "")
    nom = unicodedata.normalize("NFKD", nom)
    nom = "".join(c for c in nom if not unicodedata.combining(c))
    nom = re.sub(r"[^A-Za-z0-9]+", "-", nom).strip("-")
    if len(nom) <= uzunlik:
        return nom
    qirq = nom[:uzunlik]
    if "-" in qirq:
        qirq = qirq[:qirq.rindex("-")]
    return qirq.strip("-")


@dataclass(frozen=True)
class Bob:
    raqam: int
    nom: str
    bet_bosh: int
    bet_oxir: int
    savol: int          # kitobdagi masalalar soni (mundarija tahlilidan)
    subtopic: int       # Excel/baza qism mavzu id
    papka: str          # oquv_materiallari ichidagi qism papka nomi

    @property
    def prefiks(self) -> str:
        return "idcgeo-b%d-kitob-" % self.raqam

    @property
    def kochirma(self) -> str:
        return "IDC_geometriya_%d-mavzu_asl.tex" % self.raqam

    def fayl_asosi(self, qoshimcha: str = "") -> str:
        """Tarqatiladigan fayl nomi (kengaytmasiz).

        `IDC-geometriya_04-bob_Uchburchak-tengsizligi_qism-156`

        Nomda to'rt narsa bor: qaysi KITOB, nechanchi BOB, bobning NOMI
        va u qaysi qism-mavzuga tegishli (`qism-<subtopic id>`). Fayl
        papkasidan ajralib qolsa ham — telegramga yuborilgani, yuklab
        olingani — qayerdan kelgani nomining o'zidan o'qiladi.
        """
        asos = "%s_%02d-bob_%s_qism-%d" % (
            KITOB, self.raqam, lotin(self.nom), self.subtopic)
        return asos + qoshimcha


BOBLAR = {b.raqam: b for b in [
    Bob(1, "Burchaklar va masofalar", 3, 11, 82, 153,
        "63-mavzu_burchaklar-masofalar-va-parallel/"
        "01-qism_burchaklar-va-masofalar"),
    Bob(2, "Parallel to'g'ri chiziqlarda burchaklar", 12, 20, 65, 154,
        "63-mavzu_burchaklar-masofalar-va-parallel/"
        "02-qism_parallel-togri-chiziqlarda-burchaklar"),
    Bob(3, "Uchburchakda burchaklar", 21, 38, 110, 155,
        "64-mavzu_uchburchakda-burchaklar-va-uchburchak/"
        "01-qism_uchburchak-ichki-va-tashqi-burchaklari"),
    Bob(4, "Uchburchak tengsizligi", 39, 49, 76, 156,
        "64-mavzu_uchburchakda-burchaklar-va-uchburchak/"
        "02-qism_uchburchak-tengsizligi-tomonlar-va"),
    Bob(5, "To'g'ri burchakli uchburchak", 50, 63, 91, 157,
        "65-mavzu_togri-burchakli-uchburchak/"
        "01-qism_pifagor-teoremasi-metrik-munosabatlar"),
    Bob(6, "Sinuslar va kosinuslar teoremasi", 64, 79, 105, 160,
        "66-mavzu_sinuslar-va-kosinuslar-teoremasi/"
        "02-qism_kosinuslar-teoremasi-tomon-va-burchak"),
    Bob(7, "Uchburchak yuzi. 1-qism", 80, 93, 90, 161,
        "67-mavzu_uchburchak-yuzi/"
        "01-qism_yuza-formulalari-1-2-a-h-1-2-ab-sinc"),
    Bob(8, "Uchburchak bissektrisasi va uning xossalari", 94, 107, 85, 163,
        "68-mavzu_bissektrisa-mediana-va-balandlik/"
        "01-qism_bissektrisa-xossalari-bissektrisa"),
    Bob(9, "Uchburchak medianasi va uning xossalari", 108, 120, 80, 164,
        "68-mavzu_bissektrisa-mediana-va-balandlik/"
        "02-qism_mediana-xossalari-medianalar"),
    Bob(10, "Uchburchaklar o'xshashligi", 121, 136, 94, 167,
        "69-mavzu_uchburchaklar-tengligi-va-oxshashligi/"
        "02-qism_oxshashlik-alomatlari-oxshashlik"),
    Bob(11, "Uchburchak yuzi. 2-qism", 137, 151, 90, 167,
        "69-mavzu_uchburchaklar-tengligi-va-oxshashligi/"
        "02-qism_oxshashlik-alomatlari-oxshashlik"),
    Bob(12, "To'rtburchaklar", 152, 166, 92, 169,
        "70-mavzu_tortburchaklar/"
        "02-qism_togri-tortburchak-kvadrat-diagonallar"),
    Bob(13, "Romb va uning xossalari", 167, 179, 81, 168,
        "70-mavzu_tortburchaklar/01-qism_parallelogramm-romb-va-ularning"),
    Bob(14, "Parallelogramm va uning xossalari", 180, 193, 100,
        168, "70-mavzu_tortburchaklar/01-qism_parallelogramm-romb-va-ularning"),
    Bob(15, "Trapetsiya", 194, 207, 91, 171,
        "71-mavzu_trapetsiya/01-qism_trapetsiya-turlari-orta-chiziq"),
    Bob(16, "Trapetsiya yuzi", 208, 219, 78, 172,
        "71-mavzu_trapetsiya/02-qism_trapetsiya-yuzi-diagonallar-va-ular"),
    Bob(17, "Ko'pburchaklar", 220, 230, 79, 173,
        "72-mavzu_kopburchaklar/01-qism_kopburchak-ichki-va-tashqi"),
    Bob(18, "Aylana va doira", 231, 244, 99, 175,
        "73-mavzu_aylana-va-doira/01-qism_aylana-uzunligi-va-doira-yuzi-sektor"),
    # 19-bob: mundarijada 88 deb yozilgan edi, kitobda 89 masala
    # (257-betdagi javob kaliti ham 89 gacha boradi). 4 va 6-bobdagi
    # bilan bir xil reyestr xatosi.
    Bob(19, "Aylanada burchaklar", 245, 257, 89, 177,
        "74-mavzu_aylanada-burchaklar-vatar-urinma/"
        "01-qism_markaziy-va-ichki-chizilgan-burchaklar"),
    Bob(20, "Vatar, urinma va kesuvchining xossalari", 258, 270, 86, 178,
        "74-mavzu_aylanada-burchaklar-vatar-urinma/"
        "02-qism_vatar-urinma-va-kesuvchining"),
    Bob(21, "Uchburchakka ichki chizilgan aylana", 271, 283, 85, 179,
        "75-mavzu_uchburchak-va-tortburchakka-ichki/"
        "01-qism_uchburchakka-ichki-va-tashqi"),
    Bob(22, "Uchburchakka tashqi chizilgan aylana", 284, 296, 83, 179,
        "75-mavzu_uchburchak-va-tortburchakka-ichki/"
        "01-qism_uchburchakka-ichki-va-tashqi"),
    Bob(23, "To'rtburchak va aylana", 297, 310, 87, 180,
        "75-mavzu_uchburchak-va-tortburchakka-ichki/"
        "02-qism_tortburchak-trapetsiya-va"),
    Bob(24, "Trapetsiya va aylana", 311, 321, 75, 180,
        "75-mavzu_uchburchak-va-tortburchakka-ichki/"
        "02-qism_tortburchak-trapetsiya-va"),
    Bob(25, "Ko'pburchak va aylana", 322, 331, 61, 180,
        "75-mavzu_uchburchak-va-tortburchakka-ichki/"
        "02-qism_tortburchak-trapetsiya-va"),
    Bob(26, "Koordinatalar sistemasi", 332, 340, 85, 181,
        "76-mavzu_koordinatalar-sistemasi-va-vektorlar/"
        "01-qism_ikki-nuqta-orasidagi-masofa-kesma"),
    Bob(27, "Vektorlar. 1-qism", 341, 348, 83, 182,
        "76-mavzu_koordinatalar-sistemasi-va-vektorlar/"
        "02-qism_vektorlar-ustida-amallar-vektor"),
    Bob(28, "Vektorlar. 2-qism", 349, 359, 100, 183,
        "76-mavzu_koordinatalar-sistemasi-va-vektorlar/"
        "03-qism_skalyar-kopaytma-vektorlar-orasidagi"),
    Bob(29, "To'g'ri chiziq va aylana tenglamasi", 360, 372, 110, 184,
        "77-mavzu_togri-chiziq-va-aylana-tenglamasi/"
        "01-qism_togri-chiziq-tenglamasi-aylana"),
    Bob(30, "Cheva, Menelay, Karno va Styuart teoremalari", 373, 382, 55, 186,
        "78-mavzu_cheva-menelay-karno-va-styuart/"
        "01-qism_cheva-va-menelay-teoremalari"),
]}

JAMI_SAVOL = sum(b.savol for b in BOBLAR.values())
TAYYOR = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
          17, 18}


def bob(raqam: int) -> Bob:
    if raqam not in BOBLAR:
        raise SystemExit("XATO: %d-bob reyestrda yo'q (1..30)" % raqam)
    return BOBLAR[raqam]


if __name__ == "__main__":
    print("IDC 'Geometriya': %d bob, %d masala" % (len(BOBLAR), JAMI_SAVOL))
    qoldi = sum(b.savol for r, b in BOBLAR.items() if r not in TAYYOR)
    print("Tayyor: %s (%d masala) | Qolgan: %d bob, %d masala"
          % (sorted(TAYYOR), sum(BOBLAR[r].savol for r in TAYYOR),
             len(BOBLAR) - len(TAYYOR), qoldi))
    for r, b in BOBLAR.items():
        holat = "TAYYOR" if r in TAYYOR else "      "
        print(" %s %2d. %-46s %3d-%3d bet %4d masala  qism:%d"
              % (holat, r, b.nom[:46], b.bet_bosh, b.bet_oxir, b.savol,
                 b.subtopic))
