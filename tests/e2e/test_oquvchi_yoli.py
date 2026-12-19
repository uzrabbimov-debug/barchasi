# -*- coding: utf-8 -*-
"""O'quvchi yo'lini boshidan oxirigacha bosib o'tish.

Bu sinovlar 03.09.2026 da FOYDALANUVCHI topgan nuqsonlar uchun
yozildi. Ularning birortasi ham sintaksis yoki import xatosi emas:
kod yuklanardi, testlar o'tardi, bot «ishlayapti» ko'rinardi — lekin
o'quvchi devorga urilardi.

    • sessiya bitta savolda tugab qolishi
    • «Video joylash» tugmasi ro'yxat ochmasligi
    • «Bu qismda savol qolmadi» — chiqish yo'li yo'q ekran

Umumiy qoida: HAR EKRANDA javob bo'lsin, unda tugma bo'lsin va
o'quvchi oldinga yura olsin.
"""
import asyncio

import pytest

from bot.handlers.journey import SESSIYA_ENG_KAM


def aio(coro):
    return asyncio.run(coro)


async def _royxatdan_otkaz(o):
    """Yangi o'quvchi: til → yosh → maqsad → sinov testini o'tkazish."""
    e = await o.start()
    assert e.tugmalar, "/start javobida tugma yo'q"
    for manzil in ("lang:uz_lat", "age:17", "goal:sertifikat",
                   "placement:skip"):
        e = await o.bos(manzil)
        assert e.chaqiruvlar, f"«{manzil}» dan keyin ekran bo'sh"
    return e


# ── Ro'yxatdan o'tish ───────────────────────────────────────────

def test_royxatdan_otish_bosh_ekran_qoldirmaydi(oquvchi):
    async def yur():
        e = await oquvchi.start()
        qadamlar = [("start", e)]
        for manzil in ("lang:uz_lat", "age:17", "goal:sertifikat",
                       "placement:skip"):
            e = await oquvchi.bos(manzil)
            qadamlar.append((manzil, e))
        return qadamlar

    for nom, e in aio(yur()):
        assert e.chaqiruvlar, f"«{nom}» dan keyin bot umuman javob bermadi"
        assert e.matn.strip(), f"«{nom}» dan keyin ekran matni bo'sh"


def test_bosh_menyu_tort_tugma(oquvchi):
    """Bosh ekran: O'rganish · Mock test · Rivojim · Tahlil · Menyu."""
    e = aio(_royxatdan_otkaz(oquvchi))
    kutilgan = ["🚀 O'rganish", "🎓 Mock test", "📈 Rivojim", "📊 Tahlil", "⚙️ Menyu"]
    assert e.tugmalar == kutilgan, f"bosh menyu: {e.tugmalar}"


# ── O'rganish oqimi ─────────────────────────────────────────────

def test_organish_mavzu_ekranini_ochadi(oquvchi):
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        return await oquvchi.tugma("🚀 O'rganish")

    e = aio(yur())
    assert e.chaqiruvlar, "«O'rganish» bosilganda hech narsa chiqmadi"
    assert e.tugmalar or e.manzillar, (
        "mavzu ekranida bironta tugma yo'q — o'quvchi shu yerda qoladi")


def test_sessiya_bitta_savolda_tugamaydi(oquvchi):
    """AYNAN xabar qilingan nuqson.

    O'quvchi: «bepulda 1 test, keyin boshqa test chiqmayapti».
    Sessiya kamida `SESSIYA_ENG_KAM` savoldan iborat bo'lishi shart.
    """
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        await oquvchi.tugma("🚀 O'rganish")
        e = await oquvchi.bos_tugmani("Test")
        return await _savollarni_sana(oquvchi, e)

    soni = aio(yur())
    assert soni >= SESSIYA_ENG_KAM, (
        f"sessiyada atigi {soni} ta savol — o'quvchi darrov «Natijani "
        f"ko'rish» ga uriladi va botni buzuq deb o'ylaydi")


async def _savollarni_sana(o, e, chegara: int = 40) -> int:
    """Savollarga javob berib, nechtasi berilganini sanaydi."""
    soni = 0
    for _ in range(chegara):
        javob = next((m for m in e.manzillar if m.startswith("jans:")), None)
        if javob is None:
            break
        soni += 1
        e = await o.bos(javob)
        assert e.chaqiruvlar, "javobdan keyin ekran bo'sh qoldi"

        keyingi = next((m for m in e.manzillar
                        if m in ("jrn:next", "jrn:finish")), None)
        if keyingi is None:
            break
        e = await o.bos(keyingi)
        if keyingi == "jrn:finish":
            break
    return soni


def test_javobdan_keyin_yol_bor(oquvchi):
    """Har javobdan keyin oldinga yo'l ko'rsatilsin."""
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        await oquvchi.tugma("🚀 O'rganish")
        e = await oquvchi.bos_tugmani("Test")
        javob = next(m for m in e.manzillar if m.startswith("jans:"))
        return await oquvchi.bos(javob)

    e = aio(yur())
    assert e.tugmalar, "javobdan keyin bironta tugma yo'q"
    assert e.manzil_bor("jrn:"), (
        f"oldinga yo'l yo'q — ekrandagi tugmalar: {e.tugmalar}")


def test_sessiya_oxirida_yakun_ekrani(oquvchi):
    """Oxirgi savoldan keyin natija va davom etish yo'li bo'lsin."""
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        await oquvchi.tugma("🚀 O'rganish")
        e = await oquvchi.bos_tugmani("Test")
        await _savollarni_sana(oquvchi, e)
        return oquvchi.oxirgi

    e = aio(yur())
    assert e.chaqiruvlar, "yakun ekrani chiqmadi"
    assert e.tugmalar, "yakun ekranida tugma yo'q — o'quvchi qamalib qoladi"


# ── Boshqa bo'limlar ────────────────────────────────────────────

@pytest.mark.parametrize("tugma", ["📈 Rivojim", "📊 Tahlil", "⚙️ Menyu"])
def test_bosh_menyu_tugmalari_ishlaydi(oquvchi, tugma):
    """Har tugma javob bersin — jimgina qolmasin."""
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        return await oquvchi.tugma(tugma)

    e = aio(yur())
    assert e.chaqiruvlar, f"«{tugma}» bosilganda bot javob bermadi"
    assert e.matn.strip(), f"«{tugma}» javobida matn yo'q"


def test_menyuda_fan_va_yordam_bor(oquvchi):
    async def yur():
        await _royxatdan_otkaz(oquvchi)
        return await oquvchi.tugma("⚙️ Menyu")

    e = aio(yur())
    assert e.tugma_bor("Fan"), f"fan tanlash yo'q: {e.tugmalar}"
    assert e.tugma_bor("Yordam"), f"yordam yo'q: {e.tugmalar}"
    assert e.tugma_bor("Bosh menyu"), "orqaga qaytish yo'li yo'q"
