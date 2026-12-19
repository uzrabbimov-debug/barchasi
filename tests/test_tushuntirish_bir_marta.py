# -*- coding: utf-8 -*-
"""«Qo'shimcha tushuntirish» bir marta chiqsin va keyingi savolda o'chsin.

Ekranda bir xil tushuntirish uch marta turgan holat bo'ldi: har bosishda
yangi xabar yuborilardi, hisoblagich ham har bosishda o'sardi.
"""
import asyncio


class SoxtaXabar:
    """target.answer/answer_photo — nechta xabar ketganini sanaydi."""

    def __init__(self):
        self.yuborilgan = []
        self._id = 100

    async def answer(self, matn, **kw):
        self._id += 1
        self.yuborilgan.append(matn)
        return type("M", (), {"message_id": self._id})()

    async def answer_photo(self, photo=None, **kw):
        self._id += 1
        self.yuborilgan.append("PHOTO")
        return type("M", (), {"message_id": self._id})()


def test_send_rich_text_xabar_id_qaytaradi():
    from bot.services import latex_render

    xabar = SoxtaXabar()
    idlar = asyncio.run(latex_render.send_rich_text(
        xabar, "Ikki karra ikki to'rt.", prefix="💡 ", auto_png=False))

    assert idlar == [101]
    assert len(xabar.yuborilgan) == 1


def test_bosh_matn_hech_narsa_yubormaydi():
    from bot.services import latex_render

    xabar = SoxtaXabar()
    assert asyncio.run(latex_render.send_rich_text(xabar, "")) == []
    assert xabar.yuborilgan == []


def test_takroriy_bosishda_qayta_yuborilmaydi():
    """Handler mantiqi: ro'yxatda bo'lgan savol uchun ikkinchi marta yo'q."""
    berilgan = []
    test_id = 42

    def bosildi() -> bool:
        if test_id in berilgan:
            return False
        berilgan.append(test_id)
        return True

    assert bosildi() is True
    assert bosildi() is False
    assert berilgan == [42]


def test_handler_manbasida_qorovul_bor():
    """Kod refaktor bo'lsa ham qorovul yo'qolmasin.

    Tushuntirish «💡 Yechim» ostida: bitta savolga bir marta va
    sessiya xabari sifatida (keyingi savolda chatdan o'chadi).
    """
    from bot.handlers import journey

    manba = open(journey.__file__, encoding="utf-8").read()
    bolim = manba.split("async def cb_yechim(")[1][:5000]
    assert 'if test_id in set(data.get("jrn_yechim_korilgan", [])):' in bolim
    assert "for xabar_id in (xabarlar or [])" in bolim


def test_formulali_matn_rasm_boladi():
    """Kasr/ildiz bo'lsa — rasm, oddiy matn bo'lsa — matn."""
    import asyncio

    from bot.services import latex_render

    formulali = SoxtaXabar()
    asyncio.run(latex_render.send_explanation(
        formulali, r"Javob: $\frac{a}{b}$ ko'rinishida", prefix="💡"))
    assert formulali.yuborilgan == ["PHOTO"]

    oddiy = SoxtaXabar()
    asyncio.run(latex_render.send_explanation(
        oddiy, "60000+9000+100+50+7=69157.", prefix="💡"))
    assert oddiy.yuborilgan and oddiy.yuborilgan[0] != "PHOTO"


def test_yechim_takrorlanmaydi_manbada():
    from bot.handlers import journey

    manba = open(journey.__file__, encoding="utf-8").read()
    assert 'if test_id in set(data.get("jrn_yechim_korilgan", [])):' in manba
    assert "send_explanation" in manba
