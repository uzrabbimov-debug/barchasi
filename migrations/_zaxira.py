# -*- coding: utf-8 -*-
"""Zaxira va qator sanog'i — har ko'chirma shu yerdan boshlanadi.

NEGA ALOHIDA MODUL. Har ko'chirma o'zicha `shutil.copy` yozsa, biri
albatta WAL ni unutadi: `data/ai_ustoz.db` yonida `-wal` fayli turadi
va oddiy nusxa oxirgi tranzaksiyalarsiz chiqadi — ya'ni zaxira BOR
ko'rinadi, lekin undan tiklansa oxirgi sotuvlar yo'q. Shuning uchun
bu yerda `sqlite3` ning o'z `backup()` API si ishlatiladi: u WAL ni
ham qamrab, izchil nusxa beradi.

IKKINCHI VAZIFA — QATOR SANOG'I. Ko'chirmadan oldin va keyin har
jadvalning qatorlari sanaladi. Eski jadvalda birorta qator kamaysa,
bu MUVAFFAQIYATSIZ ko'chirma: `solishtir()` shuni topadi. Yangi
jadval qo'shilishi yoki qator ko'payishi normal.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"


def zaxira_ol(baza: str | Path = BAZA) -> Path:
    """Izchil nusxa yasaydi va yo'lini qaytaradi.

    Nom: `ai_ustoz.db.bak_YYYYMMDD_HHMMSS` — bir kunda bir necha
    ko'chirma yugursa ham nusxalar ustma-ust tushmaydi.
    """
    baza = Path(baza)
    if not baza.exists():
        raise FileNotFoundError(f"Baza topilmadi: {baza}")

    nishon = baza.with_name(
        baza.name + ".bak_" + datetime.now().strftime("%Y%m%d_%H%M%S"))

    manba = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
    nusxa = sqlite3.connect(nishon)
    try:
        manba.backup(nusxa)
    finally:
        nusxa.close()
        manba.close()
    return nishon


def jadvallar(conn: sqlite3.Connection) -> list[str]:
    return [r[0] for r in conn.execute(
        "select name from sqlite_master where type='table' "
        "and name not like 'sqlite_%' order by name")]


def qatorlar(conn: sqlite3.Connection) -> dict[str, int]:
    """Har jadvalning qator soni."""
    natija = {}
    for nom in jadvallar(conn):
        natija[nom] = conn.execute(f'select count(*) from "{nom}"').fetchone()[0]
    return natija


def solishtir(oldin: dict[str, int], keyin: dict[str, int]) -> list[str]:
    """Yo'qolgan qatorlar ro'yxati (bo'sh bo'lsa — hammasi joyida).

    Faqat KAMAYISH xato deb hisoblanadi: yangi jadval va yangi
    qatorlar ko'chirmaning maqsadi.
    """
    xatolar = []
    for nom, edi in oldin.items():
        if nom not in keyin:
            xatolar.append(f"{nom}: JADVAL YO'QOLDI ({edi} qator edi)")
        elif keyin[nom] < edi:
            xatolar.append(f"{nom}: {edi} → {keyin[nom]} ({edi - keyin[nom]} qator yo'qoldi)")
    return xatolar


def hisobot(oldin: dict[str, int], keyin: dict[str, int]) -> str:
    """Oldin/keyin jadvali — audit uchun."""
    satrlar = [f"{'jadval':32s} {'oldin':>8s} {'keyin':>8s}  farq"]
    for nom in sorted(set(oldin) | set(keyin)):
        a, b = oldin.get(nom, 0), keyin.get(nom, 0)
        belgi = "" if a == b else ("  ← YANGI" if nom not in oldin else f"  {b - a:+d}")
        satrlar.append(f"{nom:32s} {a:8d} {b:8d}{belgi}")
    return "\n".join(satrlar)
