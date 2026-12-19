# -*- coding: utf-8 -*-
"""Qisqa video dars generatori (API'siz): shablonlar ro'yxati."""
from .engine import render, preview  # noqa: F401
from . import fizika, matematika

SHABLONLAR = {s.kod: s for s in fizika.SHABLONLAR + matematika.SHABLONLAR}
FANLAR = {
    "fizika": [s.kod for s in fizika.SHABLONLAR],
    "matematika": [s.kod for s in matematika.SHABLONLAR],
}
