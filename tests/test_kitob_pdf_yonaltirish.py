# -*- coding: utf-8 -*-
"""Kitob PDF'i tez sotuvda «chek» deb olinmasin; nomidan kitob topilsin;
bir bosishda biriktirilsin, eski nusxa zaxiraga olinsin (15.11.2026)."""
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from bot.handlers.sotuv import qollanma as q
from bot.handlers.sotuv import tez_sotuv as tz


def _k(i, nom, fayl, hajm=6_000_000):
    return {"id": i, "nom": nom, "fayl_nomi": fayl, "hajm": hajm, "file_id": f"ESKI_{i}", "namuna_file_id": f"N_{i}"}


KAT = {"narx": 39000, "fanlar": {
    "fizika": {"nom": "Fizika", "emoji": "⚛️", "kitoblar": [
        _k("f2", "Fizika · Milliy sertifikat mock testlari", "UZZEHN_FIZIKA_MILLIY_SERTIFIKAT_MOCK_TESTLAR_VA_YECHIMLAR.pdf"),
        _k("fx3", "Fizika attestatsiya to‘plami 2026", "Fizika_Attestatsiya_toplami_2026.pdf")]},
    "tarix": {"nom": "Tarix", "emoji": "📜", "kitoblar": [
        _k("t6", "6-sinf · Qadimgi dunyo tarixi", "UZZEHN_6_SINF_QADIMGI_DUNYO_TARIXI_PROTECTED.pdf"),
        _k("t7u", "7-sinf · O'zbekiston tarixi", "UZZEHN_7_SINF_UZBEKISTON_TARIXI_PROTECTED.pdf"),
        _k("t7j", "7-sinf · Jahon tarixi", "UZZEHN_7_SINF_JAHON_TARIXI_PROTECTED.pdf")]},
    "geografiya": {"nom": "Geografiya", "emoji": "🌍", "kitoblar": [
        _k("g5", "5-sinf · Tabiiy geografiya", "UZZEHN_Geografiya_5-sinf_Tabiiy_geografiya.pdf"),
        _k("g6", "6-sinf · Materiklar va okeanlar", "UZZEHN_Geografiya_6-sinf_Materiklar_va_okeanlar.pdf"),
        _k("g7", "7-sinf · Materiklar va okeanlar", "UZZEHN_Geografiya_7-sinf_Materiklar_va_okeanlar.pdf"),
        _k("g7o", "7-sinf · O‘rta Osiyo va O‘zbekiston", "UZZEHN_Geografiya_7-sinf_Orta_Osiyo_va_Ozbekiston.pdf"),
        _k("g8", "8-sinf · O‘zbekiston iqtisodiy geografiyasi", "UZZEHN_Geografiya_8-sinf_Ozbekiston_iqtisodiy_geografiyasi.pdf"),
        _k("g9", "9-sinf · Jahon iqtisodiy geografiyasi", "UZZEHN_Geografiya_9-sinf_Jahon_iqtisodiy_geografiyasi.pdf"),
        _k("g10", "10-sinf · Jahon iqtisodiy geografiyasi", "UZZEHN_Geografiya_10-sinf_Jahon_iqtisodiy_geografiyasi.pdf"),
        _k("gav", "Avezov · amaliy mashg‘ulotlar", "UZZEHN_Geografiya_Avezov_amaliy_mashgulotlar.pdf"),
        _k("gms", "Milliy sertifikat variantlari", "UZZEHN_Geografiya_Milliy_sertifikat_variantlari.pdf", 564_088)]},
    "biologiya": {"nom": "Biologiya", "emoji": "🧬", "kitoblar": [
        _k("b6", "6-sinf · Biologiya", "06-sinf_Botanika_PREMIUM_QOLLANMA.pdf"),
        _k("b7", "7-sinf · Biologiya", "07-sinf_Zoologiya_PREMIUM_QOLLANMA.pdf")]},
}}


@pytest.fixture
def kat(tmp_path, monkeypatch):
    monkeypatch.setattr(q, "PAPKA", tmp_path)
    monkeypatch.setattr(q, "KATALOG", tmp_path / "katalog.json")
    monkeypatch.setattr(q, "ASL", tmp_path / "asl")
    (tmp_path / "katalog.json").write_text(json.dumps(KAT, ensure_ascii=False), encoding="utf-8")
    q._kesh["mt"] = None
    q.KITOB_KUTISH.clear()
    yield tmp_path
    q._kesh["mt"] = None
    q.KITOB_KUTISH.clear()


@pytest.mark.parametrize("nom,kutilgan", [
    ("UZZEHN_GEOGRAFIYA_5_SINF_TABIIY_GEOGRAFIYA_PROTECTED.pdf", ("geografiya", "g5")),
    ("UZZEHN_GEOGRAFIYA_6_SINF_MATERIKLAR_VA_OKEANLAR_PROTECTED.pdf", ("geografiya", "g6")),
    ("UZZEHN_GEOGRAFIYA_7_SINF_MATERIKLAR_VA_OKEANLAR_PROTECTED.pdf", ("geografiya", "g7")),
    ("UZZEHN_GEOGRAFIYA_7_SINF_ORTA_OSIYO_VA_OZBEKISTON_PROTECTED.pdf", ("geografiya", "g7o")),
    ("7-sinf Urta Osiyo geografiya.pdf", ("geografiya", "g7o")),
    ("UZZEHN_GEOGRAFIYA_8_SINF_OZBEKISTON_IQTISODIY_GEOGRAFIYASI_PROTECTED.pdf", ("geografiya", "g8")),
    ("UZZEHN_GEOGRAFIYA_9_SINF_JAHON_IQTISODIY_GEOGRAFIYASI_PROTECTED.pdf", ("geografiya", "g9")),
    ("UZZEHN_GEOGRAFIYA_10_SINF_JAHON_IQTISODIY_GEOGRAFIYASI_PROTECTED.pdf", ("geografiya", "g10")),
    ("UZZEHN_GEOGRAFIYA_MILLIY_SERTIFIKAT_PROTECTED.pdf", ("geografiya", "gms")),
    ("UZZEHN_GEOGRAFIYA_AMALIY_MASHGULOTLAR_PROTECTED.pdf", ("geografiya", "gav")),
    ("6_SINF_MATERIKLAR.pdf", ("geografiya", "g6")),
    # eski moslashlar buzilmagan
    ("UZZEHN_7_SINF_JAHON_TARIXI_PROTECTED.pdf", ("tarix", "t7j")),
    ("7_SINF_UZBEKISTON_TARIXI.pdf", ("tarix", "t7u")),
    ("07-sinf_Zoologiya_PREMIUM_QOLLANMA.pdf", ("biologiya", "b7")),
])
def test_nomdan_kitob(kat, nom, kutilgan):
    assert q._kitob_nomdan(nom) == kutilgan


def test_yorliqli_kodlar_buzilmagan(kat):
    juft = q._yorliqli_kodlar("7\nJahon tarixi\nABCDEFGHJK12\n7\nO'zbekiston tarixi\nZYXWVUTSRQ98")
    assert [j[0] for j in juft] == [("tarix", "t7j"), ("tarix", "t7u")]


def _doc(nom, mime="application/pdf", hajm=6_500_000, fid="YANGI_FID"):
    return NS(file_name=nom, mime_type=mime, file_size=hajm, file_id=fid, file_unique_id="U" + fid)


@pytest.mark.parametrize("nom,mime,kutilgan", [
    ("UZZEHN_GEOGRAFIYA_6_SINF_PROTECTED.pdf", "application/pdf", True),
    ("06-sinf_Botanika_PREMIUM_QOLLANMA.pdf", "application/pdf", True),
    ("Geografiya 9-sinf Jahon iqtisodiy.pdf", "application/pdf", True),
    ("check_8812345.pdf", "application/pdf", False),
    ("Чек 15.11.2026.pdf", "application/pdf", False),
    ("receipt.pdf", "application/pdf", False),
    ("payme_tolov.pdf", "application/pdf", False),
    ("UZZEHN_rasm.jpg", "image/jpeg", False),
])
def test_kitob_faylimi(kat, nom, mime, kutilgan):
    assert q.kitob_faylimi(_doc(nom, mime)) is kutilgan


class Xabar:
    def __init__(self, doc=None, bot=None):
        self.document = doc
        self.photo = None
        self.caption = None
        self.bot = bot
        self.chat = NS(id=1, type="private")
        self.from_user = NS(id=777, full_name="Admin", username="admin")
        self.javoblar = []

    async def reply(self, text, reply_markup=None, **_):
        self.javoblar.append((text, reply_markup))

    async def edit_text(self, text, reply_markup=None, **_):
        self.javoblar.append((text, reply_markup))

    async def edit_reply_markup(self, reply_markup=None, **_):
        self.javoblar.append(("markup", reply_markup))


class Bot:
    def __init__(self):
        self.yuklangan = []

    async def download(self, file_id, destination):
        Path(destination).write_bytes(b"%PDF-1.4 yangi")
        self.yuklangan.append(file_id)

    async def send_message(self, *a, **k):
        pass


ADMIN = NS(role="admin", id=1)
SOTUVCHI = NS(role="seller", id=2)


def _tugma(xabar, data, alert=None):
    async def javob(text=None, show_alert=False, **_):
        if alert is not None and text:
            alert.append(text)
    return NS(data=data, from_user=NS(id=777), message=xabar, answer=javob)


def test_filtr_admin_va_chek(kat):
    f = q.KitobFayl()
    run = asyncio.run
    assert run(f(Xabar(_doc("UZZEHN_GEOGRAFIYA_6_SINF_PROTECTED.pdf")), user=ADMIN)) is True
    assert run(f(Xabar(_doc("check_8812345.pdf")), user=ADMIN)) is False
    assert run(f(Xabar(_doc("UZZEHN_GEOGRAFIYA_6_SINF_PROTECTED.pdf")), user=SOTUVCHI)) is False


def test_biriktirish_oqimi(kat):
    async def ish():
        bot = Bot()
        eski_asl = q._asl_yol("geografiya", "g7o")
        eski_asl.parent.mkdir(parents=True)
        eski_asl.write_bytes(b"%PDF-1.4 eski")
        x = Xabar(_doc("UZZEHN_GEOGRAFIYA_7_SINF_ORTA_OSIYO_VA_OZBEKISTON_PROTECTED.pdf"))
        await q.kitob_pdf_qabul(x, bot)
        matn, kb = x.javoblar[-1]
        assert "chek emas" in matn and "O‘rta Osiyo" in matn and "⚠️" in matn and "allaqachon bor" in matn
        tok = next(iter(q.KITOB_KUTISH))
        assert kb.inline_keyboard[0][0].callback_data == f"ql:ko:{tok}:geografiya:g7o"
        assert kb.inline_keyboard[0][0].text.startswith("♻️")
        # hali hech narsa yozilmagan
        assert q.kitob("geografiya", "g7o")["file_id"] == "ESKI_g7o"
        await q.cb_kitob_pdf(_tugma(x, f"ql:ko:{tok}:geografiya:g7o"), user=ADMIN, bot=bot)
        k = q.kitob("geografiya", "g7o")
        assert k["file_id"] == "YANGI_FID" and k["fayl_nomi"].endswith("PROTECTED.pdf")
        assert k["oldingi"]["file_id"] == "ESKI_g7o"
        assert eski_asl.read_bytes() == b"%PDF-1.4 yangi"
        zax = list((q.ASL / "eski").glob("geografiya__g7o_*.pdf"))
        assert len(zax) == 1 and zax[0].read_bytes() == b"%PDF-1.4 eski"
        assert "✅ PDF saqlandi" in x.javoblar[-1][0] and "Kod" in x.javoblar[-1][0]
        # ikkinchi bosish — eskirgan
        alert = []
        await q.cb_kitob_pdf(_tugma(x, f"ql:ko:{tok}:geografiya:g7o", alert), user=ADMIN, bot=bot)
        assert alert and "eskirgan" in alert[0]
        assert bot.yuklangan == ["YANGI_FID"]
        # boshqa kitoblar o'zgarmagan
        assert q.kitob("geografiya", "g7")["file_id"] == "ESKI_g7"
    asyncio.run(ish())


def test_tanlov_va_bekor(kat):
    async def ish():
        bot = Bot()
        x = Xabar(_doc("UZZEHN_GEOGRAFIYA_YANGI_NASHR.pdf"))
        await q.kitob_pdf_qabul(x, bot)
        matn, kb = x.javoblar[-1]
        tok = next(iter(q.KITOB_KUTISH))
        assert "Qaysi kitobga" in matn          # fan nomdan aniqlandi — kitoblar ro'yxati
        assert kb.inline_keyboard[0][0].callback_data == f"ql:kb:{tok}:geografiya:g5"
        await q.cb_kitob_pdf(_tugma(x, f"ql:kt:{tok}:0"), user=ADMIN, bot=bot)
        assert "Qaysi fanning" in x.javoblar[-1][0]
        await q.cb_kitob_pdf(_tugma(x, f"ql:kf:{tok}:tarix"), user=ADMIN, bot=bot)
        assert x.javoblar[-1][1].inline_keyboard[0][0].callback_data == f"ql:kb:{tok}:tarix:t6"
        await q.cb_kitob_pdf(_tugma(x, f"ql:kx:{tok}"), user=ADMIN, bot=bot)
        assert "Bekor" in x.javoblar[-1][0] and not q.KITOB_KUTISH
        assert q.kitob("tarix", "t6")["file_id"] == "ESKI_t6"
        # admin bo'lmagan bosa — hech narsa
        q.KITOB_KUTISH["abcd1234"] = dict(t=0, file_id="Z", nom="z.pdf", hajm=1)
        n = len(x.javoblar)
        await q.cb_kitob_pdf(_tugma(x, "ql:ko:abcd1234:tarix:t6"), user=SOTUVCHI, bot=bot)
        assert len(x.javoblar) == n and q.kitob("tarix", "t6")["file_id"] == "ESKI_t6"
    asyncio.run(ish())


def test_tez_sotuv_kitobni_chek_qilmaydi(kat):
    async def ish():
        oldin = dict(tz.KUTISH)
        x = Xabar(_doc("UZZEHN_GEOGRAFIYA_8_SINF_PROTECTED.pdf"), bot=Bot())
        await tz.chek_keldi(x, state=None, session=None, user=SOTUVCHI)
        assert "chek sifatida yozilmadi" in x.javoblar[-1][0]
        x2 = Xabar(_doc("UZZEHN_GEOGRAFIYA_8_SINF_OZBEKISTON_IQTISODIY_PROTECTED.pdf"), bot=Bot())
        await tz.chek_keldi(x2, state=None, session=None, user=ADMIN)
        assert "Kitob fayli keldi" in x2.javoblar[-1][0]
        assert dict(tz.KUTISH) == oldin
    asyncio.run(ish())
