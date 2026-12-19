# -*- coding: utf-8 -*-
"""Mini App javob varaqasi API — uchdan-uchgacha.

Tekshiriladigan narsa: kod bilan ochish, har bosishning saqlanishi,
javobsiz holatning saqlanishi, taymer serverdan hisoblanishi va
natijaning bot bilan bir xil chiqishi.

`fastapi.testclient` ishlatiladi; baza vaqtinchalik faylga yo'naltiriladi.
"""
import os
import tempfile

import pytest

os.environ.setdefault("DEV_AUTH_BYPASS", "true")
os.environ.setdefault("ADMIN_IDS", "999001")

_BAZA = os.path.join(tempfile.mkdtemp(), "api_sinov.db").replace("\\", "/")


@pytest.fixture(scope="module")
def mijoz():
    """Vaqtinchalik baza bilan API mijozi.

    `DATABASE_URL` ni muhitga yozish yetmaydi: boshqa test modullari
    `bot.database` ni oldinroq import qilgan bo'lsa, `engine` allaqachon
    JONLI bazaga bog'langan bo'ladi va sinov unga yozib yuboradi.
    Shuning uchun sessiya yasovchisi modul darajasida almashtiriladi.
    """
    import asyncio

    from fastapi.testclient import TestClient
    from sqlalchemy.ext.asyncio import (
        AsyncSession, async_sessionmaker, create_async_engine)

    import bot.database as db
    import webapp.deps as deps
    import webapp.mock_api as mock_api
    from bot.database import Base, Subject, User
    from bot.services import mock_engine as me
    from bot.services import mock_store as store
    from webapp.server import app

    engine = create_async_engine(f"sqlite+aiosqlite:///{_BAZA}")
    SessionLocal = async_sessionmaker(engine, expire_on_commit=False,
                                      class_=AsyncSession)
    # `from bot.database import SessionLocal` nomni import paytida bog'laydi —
    # shuning uchun har uch modulda alohida almashtiriladi.
    db.SessionLocal = SessionLocal
    deps.SessionLocal = SessionLocal
    mock_api.SessionLocal = SessionLocal

    # Autentifikatsiya: muhit o'zgaruvchisiga tayanmaymiz — `settings` boshqa
    # test moduli tomonidan allaqachon yuklangan bo'lishi mumkin. FastAPI'ning
    # o'z mexanizmi bu holatdan xoli.
    app.dependency_overrides[deps.get_current_user] = lambda: deps.AuthUser(
        tg_id=999001, first_name="Admin Sinov")

    async def tayyorla():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with SessionLocal() as s:
            s.add(Subject(id=1, code="math", name_uz_lat="Matematika",
                          name_uz_cyr="Математика", order=1, is_active=True))
            s.add(User(tg_user_id=999001, first_name="Admin Sinov",
                       phone="+998901234567", role="admin"))
            await s.commit()
            mock = await store.mock_yarat(
                s, nom="Sinov mock", subject_id=1,
                struktura=store.struktura_yasa(yopiq=3, ochiq=1),
                kalitlar=me.kalitlarni_ajrat("1A 2B 3C 4a) 12; 4b) 4/pi"),
                kod="275", vaqt_daqiqa=150)
            mock.is_published = True
            await s.commit()

    asyncio.run(tayyorla())
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _och(mijoz):
    javob = mijoz.post("/api/mock/open", json={"code": "275"})
    assert javob.status_code == 200, javob.text
    return javob.json()


# ---------- Ochish ----------

def test_kod_bilan_ochiladi(mijoz):
    d = _och(mijoz)
    assert d["mock"]["name"] == "Sinov mock"
    assert d["mock"]["code"] == "275"
    assert d["mock"]["keyboard"] == "math"        # matematika -> formulali


def test_varaqada_hamma_pozitsiya_bor(mijoz):
    d = _och(mijoz)
    pozitsiya = sum(len(q["parts"]) for q in d["rows"])
    assert len(d["rows"]) == 4                    # 4 topshiriq
    assert pozitsiya == 5                         # ochiq savol a) va b)


def test_yopiq_savolda_variantlar_ochiqda_yoq(mijoz):
    d = _och(mijoz)
    yopiq = d["rows"][0]
    ochiq = d["rows"][3]
    assert yopiq["options"] == ["A", "B", "C", "D"] and yopiq["input"] == "choice"
    assert ochiq["options"] == [] and ochiq["input"] == "math"


def test_notogri_kod_404(mijoz):
    assert mijoz.post("/api/mock/open", json={"code": "000"}).status_code == 404


def test_ochish_tugatilmagan_urinishni_davom_ettiradi(mijoz):
    birinchi = _och(mijoz)
    ikkinchi = _och(mijoz)
    assert birinchi["attempt_id"] == ikkinchi["attempt_id"]


# ---------- Javob ----------

def test_javob_saqlanadi_va_qaytib_keladi(mijoz):
    d = _och(mijoz)
    mijoz.post("/api/mock/answer", json={
        "attempt_id": d["attempt_id"], "slot": 1, "part": "", "value": "A"})

    yangi = _och(mijoz)
    saqlangan = {(j["slot"], j["part"]): j["value"] for j in yangi["answers"]}
    assert saqlangan[(1, "")] == "A"


def test_javobni_ochirish_javobsiz_qoldiradi(mijoz):
    d = _och(mijoz)
    yol = {"attempt_id": d["attempt_id"], "slot": 2, "part": ""}
    mijoz.post("/api/mock/answer", json={**yol, "value": "B"})
    mijoz.post("/api/mock/answer", json={**yol, "value": None})

    yangi = _och(mijoz)
    saqlangan = {(j["slot"], j["part"]): j["value"] for j in yangi["answers"]}
    assert saqlangan[(2, "")] == ""


def test_ochiq_javob_erkin_yozuvda(mijoz):
    d = _och(mijoz)
    mijoz.post("/api/mock/answer", json={
        "attempt_id": d["attempt_id"], "slot": 4, "part": "b", "value": "4/π"})

    natija = mijoz.post("/api/mock/finish",
                        json={"attempt_id": d["attempt_id"]}).json()
    xarita = {x["belgi"]: x["holat"] for x in natija["map"]}
    assert xarita["4b"] == "togri"                # 4/π == 4/pi


def test_taymer_serverdan_keladi(mijoz):
    d = _och(mijoz)
    assert d["remaining_seconds"] is not None
    assert 0 < d["remaining_seconds"] <= 150 * 60


# ---------- Natija ----------

def test_natija_javobsizni_notogridan_ajratadi(mijoz):
    d = _och(mijoz)
    natija = mijoz.post("/api/mock/finish",
                        json={"attempt_id": d["attempt_id"]}).json()

    assert natija["correct"] + natija["wrong"] + natija["blank"] == 5
    assert natija["blank"] >= 1
    assert "level" in natija and "percent" in natija


def test_natija_qayta_oqiladi(mijoz):
    d = _och(mijoz)
    urinish = d["attempt_id"]
    mijoz.post("/api/mock/finish", json={"attempt_id": urinish})

    javob = mijoz.get(f"/api/mock/result/{urinish}")
    assert javob.status_code == 200
    assert javob.json()["attempt_id"] == urinish


def test_yakunlangan_urinishga_javob_yozilmaydi(mijoz):
    d = _och(mijoz)
    mijoz.post("/api/mock/finish", json={"attempt_id": d["attempt_id"]})
    javob = mijoz.post("/api/mock/answer", json={
        "attempt_id": d["attempt_id"], "slot": 1, "part": "", "value": "D"})
    assert javob.status_code == 409


def test_varaqa_sahifasi_ochiladi(mijoz):
    javob = mijoz.get("/mock")
    assert javob.status_code == 200
    assert "Javob varaqasi" in javob.text


# ---------- Savol rasmlari ----------

def test_rasmsiz_mockda_rasm_belgisi_yoq(mijoz):
    """Rasm tayyorlanmagan mockda varaqa bo'sh quti chizmasligi kerak."""
    d = _och(mijoz)
    assert all(q["has_image"] is False for q in d["rows"])


def test_rasm_bor_bolsa_beriladi(mijoz, tmp_path, monkeypatch):
    """Rasm mavjud bo'lsa — PNG qaytadi va varaqa uni so'raydi."""
    import asyncio

    from sqlalchemy import select

    import bot.database as db
    from bot.mock_models import MockTest
    from bot.services import mock_store as store

    d = _och(mijoz)

    async def slugni_ol():
        async with db.SessionLocal() as s:
            return (await s.execute(select(MockTest.slug))).scalars().first()

    papka = tmp_path / asyncio.run(slugni_ol())
    papka.mkdir()
    # Eng kichik haqiqiy PNG (1×1, oq)
    (papka / "01.png").write_bytes(bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4"
        "890000000a49444154789c6360000002000100fd6dd0290000000049454e44ae"
        "426082"))
    monkeypatch.setattr(store, "RASM_ILDIZ", tmp_path)

    javob = mijoz.get(f"/api/mock/rasm/{d['attempt_id']}/1")
    assert javob.status_code == 200
    assert javob.headers["content-type"] == "image/png"
    assert javob.content[:4] == bytes([0x89, 0x50, 0x4E, 0x47])

    # Varaqa endi rasm borligini aytadi
    assert _och(mijoz)["rows"][0]["has_image"] is True


def test_yoq_rasm_404(mijoz):
    d = _och(mijoz)
    assert mijoz.get(f"/api/mock/rasm/{d['attempt_id']}/99").status_code == 404


def test_begona_urinishning_rasmi_berilmaydi(mijoz):
    """Rasm faqat urinish egasiga — aks holda e'lon qilinmagan savollar
    havola orqali tarqalib ketardi."""
    assert mijoz.get("/api/mock/rasm/999999/1").status_code == 404


# ---------- Ism va telefon Mini App ichida ----------

def test_profil_yetishmasa_428(mijoz):
    """Ism/telefon yo'q bo'lsa varaqa 428 qaytaradi — sahifa o'z ekranini
    ochadi, foydalanuvchi botga qaytarilmaydi."""
    import asyncio

    from sqlalchemy import select

    import bot.database as db
    from bot.database import User

    async def tozala():
        async with db.SessionLocal() as s:
            u = (await s.execute(
                select(User).where(User.tg_user_id == 999001))).scalar_one()
            eski = (u.first_name, u.phone)
            u.phone = None
            await s.commit()
            return eski

    async def tikla(eski):
        async with db.SessionLocal() as s:
            u = (await s.execute(
                select(User).where(User.tg_user_id == 999001))).scalar_one()
            u.first_name, u.phone = eski
            await s.commit()

    eski = asyncio.run(tozala())
    try:
        javob = mijoz.post("/api/mock/open", json={"code": "275"})
        assert javob.status_code == 428

        kerak = mijoz.get("/api/mock/profile").json()["needs"]
        assert kerak == ["phone"]

        saqlash = mijoz.post("/api/mock/profile",
                             json={"name": "Sinov O'quvchi", "phone": "901234567"})
        assert saqlash.status_code == 200
        assert saqlash.json()["phone"] == "+998901234567"

        # Endi varaqa ochiladi
        assert mijoz.post("/api/mock/open", json={"code": "275"}).status_code == 200
    finally:
        asyncio.run(tikla(eski))


def test_notogri_raqam_qabul_qilinmaydi(mijoz):
    javob = mijoz.post("/api/mock/profile", json={"phone": "123"})
    assert javob.status_code == 422
