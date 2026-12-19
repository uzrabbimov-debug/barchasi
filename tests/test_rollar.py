# -*- coding: utf-8 -*-
"""Rollar: kim nima qila oladi.

Nega qat'iy tekshiriladi. Huquq xatosi jimgina o'tadi — hech qanday xato
xabari chiqmaydi, shunchaki noto'g'ri odam noto'g'ri tugmani ko'radi.
Uch narsa muhim:

  • rolni faqat BOSH ADMIN beradi (bosh adminning o'zi `.env` dan);
  • video admin faqat O'Z FANIGA video qo'yadi;
  • mutaxassis faqat tahlilni ko'radi.
"""
import pytest

from bot.database import User
from bot.services import rollar


def _u(rol: str = "free", tg: int = 500, fan: int | None = None) -> User:
    return User(id=1, tg_user_id=tg, first_name="Sinov", role=rol,
                role_subject_id=fan)


@pytest.fixture(autouse=True)
def env_bosh_admin(monkeypatch):
    """`.env` dagi ADMIN_IDS — bitta bosh admin."""
    from bot.config import settings

    monkeypatch.setattr(type(settings), "admin_ids_list",
                        property(lambda self: [999]), raising=False)


# ---------- Bosh admin ----------

def test_env_dagi_odam_bosh_admin():
    assert rollar.bosh_admin_mi(_u("free", tg=999))
    assert rollar.rol(_u("admin", tg=999)) == rollar.BOSH_ADMIN


def test_oddiy_admin_bosh_admin_emas():
    """Botdan berilgan admin roli bosh adminlik bermaydi."""
    admin = _u("admin", tg=500)
    assert rollar.admin_mi(admin)
    assert not rollar.bosh_admin_mi(admin)


def test_bosh_admin_hamma_huquqqa_ega():
    bosh = _u("admin", tg=999)
    assert rollar.admin_mi(bosh)
    assert rollar.mutaxassis_mi(bosh)
    assert rollar.video_yuklay_oladi(bosh, subject_id=4)


# ---------- Video admin ----------

def test_video_admin_faqat_oz_faniga():
    fizikachi = _u(rollar.VIDEO, fan=4)
    assert rollar.video_yuklay_oladi(fizikachi, subject_id=4)
    assert not rollar.video_yuklay_oladi(fizikachi, subject_id=5)


def test_video_admin_fan_cheklovi_qaytariladi():
    assert rollar.fan_cheklovi(_u(rollar.VIDEO, fan=4)) == 4
    assert rollar.fan_cheklovi(_u("admin")) is None      # adminda cheklov yo'q


def test_video_admin_boshqa_huquq_olmaydi():
    videochi = _u(rollar.VIDEO, fan=4)
    assert not rollar.admin_mi(videochi)
    assert not rollar.bosh_admin_mi(videochi)
    assert not rollar.mutaxassis_mi(videochi)


def test_eski_expert_roli_video_deb_oqiladi():
    """Bazadagi eski nom bilan ishlaganlar huquqini yo'qotmasin."""
    eski = _u("expert", fan=4)
    assert rollar.rol(eski) == rollar.VIDEO
    assert rollar.video_yuklay_oladi(eski, subject_id=4)


# ---------- Mutaxassis ----------

def test_mutaxassis_faqat_tahlil():
    m = _u(rollar.MUTAXASSIS)
    assert rollar.mutaxassis_mi(m)
    assert not rollar.admin_mi(m)
    assert not rollar.video_yuklay_oladi(m, subject_id=4)


def test_oquvchida_hech_qanday_huquq_yoq():
    oquvchi = _u("free")
    assert not rollar.admin_mi(oquvchi)
    assert not rollar.mutaxassis_mi(oquvchi)
    assert not rollar.video_yuklay_oladi(oquvchi)
    assert not rollar.bosh_admin_mi(oquvchi)


def test_beriladigan_rollar_ichida_bosh_admin_yoq():
    """Bosh adminlikni botdan berib bo'lmaydi — faqat `.env` orqali."""
    assert rollar.BOSH_ADMIN not in rollar.BERILADIGAN
