# -*- coding: utf-8 -*-
"""Tarif qoidasi bitta joyda va HAR IKKI oqimda bir xil.

Ikkita alohida nuqson shu yerda qulflanadi:

1. Sessiya kunlik chegarani bir o'zi yeb qo'ymasin.
   (30 talik sessiya + 20 talik chegara = o'quvchi bitta testdan keyin
   devorga urilardi; foydalanuvchi xabari 02.09.2026.)

2. Mini ilova bot bilan BIR XIL qoidadan foydalansin.
   (`webapp/journey_api.py` bepul o'quvchiga 30 ta savol berardi —
   botdagi chegara mini ilova orqali chetlab o'tilardi.)
"""
import inspect

from bot.config import settings
from bot.database import User
from bot.services import tarif


def _bepul(ishlangan: int = 0) -> User:
    return User(id=-1, tg_user_id=-1, role="free", daily_test_count=ishlangan)


def _premium_user() -> User:
    from datetime import datetime, timedelta

    return User(id=-2, tg_user_id=-2, role="premium",
                premium_until=datetime.utcnow() + timedelta(days=30))


# ── 1. Sessiya va kunlik chegara ────────────────────────────────

def test_sessiya_kunlik_chegaradan_kichik():
    assert tarif.BEPUL_SESSIYA < tarif.KUNLIK_BEPUL, (
        "Bepul sessiya kunlik chegaraga teng yoki katta — o'quvchi bitta "
        "testdan keyin bloklanadi (aynan shu xato bo'lgan).")


def test_kun_bir_necha_sessiyaga_bolinadi():
    ishlangan, sessiyalar = 0, 0
    while not tarif.chegara_tugadimi(_bepul(ishlangan)) and sessiyalar < 50:
        ishlangan += tarif.sessiya_hajmi(_bepul(ishlangan),
                                         settings.JOURNEY_QUESTIONS)
        sessiyalar += 1
    assert sessiyalar >= 2, f"kuniga atigi {sessiyalar} sessiya"


def test_sessiya_hech_qachon_bosh_bolmaydi():
    """Chegara tugagan holatda ham nol savolli sessiya yasalmasin."""
    assert tarif.sessiya_hajmi(_bepul(tarif.KUNLIK_BEPUL), 30) >= 1
    assert tarif.sessiya_hajmi(_bepul(tarif.KUNLIK_BEPUL - 1), 30) == 1


def test_qolgan_savol_kamayadi():
    assert tarif.qolgan_savol(_bepul(0)) == tarif.KUNLIK_BEPUL
    assert tarif.qolgan_savol(_bepul(3)) == tarif.KUNLIK_BEPUL - 3
    assert tarif.qolgan_savol(_bepul(999)) == 0


def test_chegara_tugadimi():
    assert not tarif.chegara_tugadimi(_bepul(0))
    assert tarif.chegara_tugadimi(_bepul(tarif.KUNLIK_BEPUL))


# ── 2. Kurs a'zosiga tegilmagan ─────────────────────────────────

def test_premium_toliq_toplam_oladi():
    u = _premium_user()
    assert tarif.sessiya_hajmi(u, settings.JOURNEY_QUESTIONS) == \
        settings.JOURNEY_QUESTIONS
    assert tarif.qolgan_savol(u) == -1
    assert not tarif.chegara_tugadimi(u)


# ── 3. Bot va mini ilova bir manbadan ───────────────────────────

def test_miniapp_sessiya_hajmini_tarifdan_oladi():
    """`journey_api` to'g'ridan-to'g'ri `JOURNEY_QUESTIONS` ishlatmasin."""
    from webapp import journey_api

    manba = inspect.getsource(journey_api.olchov)
    assert "tarif.sessiya_hajmi" in manba, (
        "Mini ilova sessiya hajmini tarif modulidan olishi shart — "
        "aks holda botdagi chegara bu yerdan chetlab o'tiladi.")


def test_miniapp_qism_yoli_ham_chegarani_tekshiradi():
    """Savol beradigan HAR yo'l kunlik chegarani tekshirsin."""
    from webapp import journey_api

    manba = inspect.getsource(journey_api.qism)
    assert "check_daily_limit" in manba, (
        "/qism yo'lida kunlik chegara tekshirilmayapti — bepul o'quvchi "
        "shu orqali cheksiz savol oladi.")


def test_eski_nom_yangi_qiymatga_ishora_qiladi():
    """`DAILY_FREE_LIMIT` o'nlab joyda import qilingan — u ham yangilansin."""
    from bot.services.test_engine import DAILY_FREE_LIMIT

    assert DAILY_FREE_LIMIT == tarif.KUNLIK_BEPUL
