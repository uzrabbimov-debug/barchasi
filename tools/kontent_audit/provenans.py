# -*- coding: utf-8 -*-
"""PROVENANS MODELI — savol qanday tasniflanadi (egasining qarori, 18.09.2026).

Bu modul YAGONA manba: tasnif nomlari, ularning ma'nosi va o'quvchiga
ko'rinish huquqi faqat shu yerda belgilanadi. Bank quruvchisi ham,
sinovlar ham shu jadvalga tayanadi — ikki joyda ikki xil qoida
bo'lmaydi.

EGASINING QARORI (qisqa):

  · darslik mazmunidan TUZILGAN savol o'chirilmaydi;
  · lekin uni RASMIY / REAL IMTIHON savoli deb belgilash TAQIQLANADI;
  · u `UZZEHN_PRACTICE` bo'lib, provenansi doim saqlanadi;
  · mashina aralashtirgan (`tarix_5d`) to'plam ekspert ko'rigisiz
    o'quvchiga BERILMAYDI;
  · o'quvchiga ko'rinadi: OFFICIAL + SOURCE_VERIFIED + TASDIQLANGAN
    UZZEHN_PRACTICE.

`UZZEHN_PRACTICE` ning o'zi yetarli EMAS: unga qo'shimcha `tasdiq`
holati kerak va u ekspert namunasi natijasidan keyin beriladi. Shu
sababli hozir student-usable to'plam `UZZEHN_PRACTICE` ni O'Z ICHIGA
OLMAYDI.
"""
from __future__ import annotations

# ── Tasniflar ────────────────────────────────────────────────────
OFFICIAL = "OFFICIAL"
SOURCE_VERIFIED = "SOURCE_VERIFIED"
UZZEHN_PRACTICE = "UZZEHN_PRACTICE"
SOURCE_UNRESOLVED = "SOURCE_UNRESOLVED"
EXPERIMENTAL = "EXPERIMENTAL"
QUARANTINED = "QUARANTINED"
INVALID = "INVALID"

TASNIFLAR = (OFFICIAL, SOURCE_VERIFIED, UZZEHN_PRACTICE, SOURCE_UNRESOLVED,
             EXPERIMENTAL, QUARANTINED, INVALID)

IZOHLAR = {
    OFFICIAL: "rasmiy Milliy sertifikat topshirig'i, manba fayl+bet bilan tasdiqlangan",
    SOURCE_VERIFIED: "aniq manbadan KO'CHIRILGAN, fayl+bet tekshirilgan",
    UZZEHN_PRACTICE: "darslik/manba mazmunidan TUZILGAN mashq savoli; rasmiy emas",
    SOURCE_UNRESOLVED: "manba ko'rsatkichi bor, lekin ko'rsatkich hech narsaga "
                       "olib bormaydi (daftar yo'q) — daraja aniqlanmagan",
    EXPERIMENTAL: "mashina tuzgan/aralashtirgan; ekspert ko'rigisiz ishlatilmaydi",
    QUARANTINED: "struktura nuqsoni yoki javob kaliti yo'q",
    INVALID: "tuzatib bo'lmaydigan yozuv",
}

# O'QUVCHIGA KO'RINISH HUQUQI. Bu yagona haqiqat manbasi.
#
# `UZZEHN_PRACTICE` uchun `False`: egasining 13-qarori bo'yicha u faqat
# TASDIQLANGAN bo'lsa ko'rinadi, tasdiq esa ekspert namunasidan keyin.
OQUVCHIGA_KORINADI = {
    OFFICIAL: True,
    SOURCE_VERIFIED: True,
    UZZEHN_PRACTICE: False,      # tasdiqdan keyin `tasdiq='APPROVED'` bilan ochiladi
    SOURCE_UNRESOLVED: False,
    EXPERIMENTAL: False,
    QUARANTINED: False,
    INVALID: False,
}

# Tasdiq holati (ekspert ko'rigi natijasi).
TASDIQ_YOQ = "PENDING"
TASDIQ_BERILDI = "APPROVED"
TASDIQ_RAD = "REJECTED"
TASDIQ_TUZATISH = "FIX"
TASDIQLAR = (TASDIQ_YOQ, TASDIQ_BERILDI, TASDIQ_RAD, TASDIQ_TUZATISH)


def oquvchiga_ochiqmi(tasnif: str, tasdiq: str) -> bool:
    """Savol o'quvchiga berilishi mumkinmi — YAGONA qaror nuqtasi."""
    if tasnif == UZZEHN_PRACTICE:
        # Tuzilgan savol faqat EKSPERT tasdig'idan keyin ochiladi.
        return tasdiq == TASDIQ_BERILDI
    return bool(OQUVCHIGA_KORINADI.get(tasnif, False))


# ── Manba prefiksi -> tasnif ─────────────────────────────────────
#
# Har qator uchun DALIL ko'rsatilgan: nega shu daraja berilgan.
MANBA_TASNIFI = {
    "har-mavzu-20": (
        UZZEHN_PRACTICE,
        "6-sinf DOCX: «49 mavzu x 20 test = 980», «Savollar aynan "
        "ko'chirilmagan»; 10 tayanch fakt x 2 usul",
        "mavzularboyicha/tarix/Milliy sertifikat testlari/"
        "6_sinf_qadimgi_dunyo_tarixi_har_mavzu_20_test.docx"),
    "har-mavzu-20-7uz": (
        UZZEHN_PRACTICE,
        "7-sinf O'zbekiston DOCX: «Savollar rasmiy topshiriqlardan "
        "so'zma-so'z ko'chirilmagan… original tuzildi»",
        "fanlar/tarix/testlar/7_sinf_ozbekiston_tarixi_har_mavzu_20_test.docx"),
    "har-mavzu-20-7jahon": (
        UZZEHN_PRACTICE,
        "7-sinf Jahon DOCX: «23 MAVZU / 460 TEST», tuzish prinsipi "
        "hujjatning o'zida yozilgan",
        "fanlar/tarix/testlar/7_sinf_jahon_tarixi_har_mavzu_20_test.docx"),
    "bank": (
        SOURCE_UNRESOLVED,
        "`bank:<id>` -> `question_bank_v2` daftari; u 25 ta lokal baza "
        "nusxasining BIRORTASIDA yo'q, ya'ni fayl+bet tiklanmaydi",
        None),
    "admin": (
        QUARANTINED,
        "admin qo'lda kiritgan, manba yozilmagan",
        None),

    # ── FIZIKA ───────────────────────────────────────────────────
    #
    # `inova` — loyihaning fizika uchun ASOSIY manbasi (egasining
    # oldingi qarori). Nega `SOURCE_VERIFIED`, tarixdagi `bank` dan
    # farqli o'laroq: uch dalil BIRGA mavjud —
    #   1. manba hujjati diskda turibdi
    #      (`fanlar/fizika/INOVA/Innova to'plam 2023.pdf`);
    #   2. provenans SAVOL DARAJASIDA yozilgan
    #      (`inova:INNOVA_001:7` = qaysi to'plam, nechanchi savol),
    #      143 to'plamning hammasi bazada uchraydi;
    #   3. har savolning rasmi diskda mavjud — 6 135 dan 6 135 tasi.
    # Ya'ni savoldan manbaga qaytish yo'li UZILMAGAN.
    "inova": (
        SOURCE_VERIFIED,
        "INOVA to'plami: manba PDF diskda, provenans savol darajasida "
        "(`inova:INNOVA_NNN:M`), 143/143 to'plam bazada, rasm 6135/6135 "
        "diskda topildi",
        "fanlar/fizika/INOVA/Innova to'plam 2023.pdf"),
}


def tasnifla(manba_prefiksi: str) -> tuple[str, str, str | None]:
    """Manba prefiksidan tasnif, dalil va manba faylini beradi."""
    return MANBA_TASNIFI.get(
        manba_prefiksi,
        (QUARANTINED, "manba prefiksi tanilmadi", None))
