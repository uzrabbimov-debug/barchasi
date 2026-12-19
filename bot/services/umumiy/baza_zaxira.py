# -*- coding: utf-8 -*-
"""Bazaning xavfsiz nusxasi — SQLite online backup orqali.

Nega `cp` emas. Baza WAL rejimida ishlaydi: yozuvlar avval
`ai_ustoz.db-wal` ga tushadi va faqat keyin asosiy faylga ko'chadi.
Bot ishlab turganda faylni oddiy ko'chirsak, nusxaga WAL dagi oxirgi
tranzaksiyalar TUSHMAYDI — ba'zan buzilgan faylga ham tushib qolamiz.
`sqlite3.Connection.backup()` esa bazani o'z ichidan, izchil holatda
ko'chiradi: bot to'xtatilmaydi, original fayl o'zgartirilmaydi.

Original faylga bu modul FAQAT o'qish uchun ulanadi (`mode=ro`):
VACUUM ham, migratsiya ham, WAL checkpoint ham qilinmaydi.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

try:                                   # Windowsda tzdata bo'lmasligi mumkin
    from zoneinfo import ZoneInfo
    TOSHKENT = ZoneInfo("Asia/Tashkent")
except Exception:                      # pragma: no cover
    from datetime import timedelta, timezone
    TOSHKENT = timezone(timedelta(hours=5), "Asia/Tashkent")

# Telegram hujjat chegarasi 50 MB — o'zimizga zaxira qoldiramiz.
ENG_KATTA_MB = 45

# Hisobotda ko'rsatiladigan jadvallar: (yorliq, jadval nomi).
# `questions` va `subscriptions` nomli jadval yo'q — savollar `tests` va
# `question_bank` da, obunalar `user_subject_subscriptions` da turadi.
ASOSIY_JADVALLAR = (
    ("users", "users"),
    ("subjects", "subjects"),
    ("topics", "topics"),
    ("questions", "tests"),
    ("question_bank", "question_bank"),
    ("subscriptions", "user_subject_subscriptions"),
    ("payments", "payments"),
    ("test_attempts", "test_attempts"),
    ("mock_tests", "mock_tests"),
    ("lessons", "lessons"),
    ("staff_roles", "staff_roles"),
)


@dataclass
class Zaxira:
    yol: Path
    hajm: int
    sha256: str
    vaqt: datetime
    quick_check: str
    integrity_check: str
    foreign_key_check: int
    jadvallar: dict = field(default_factory=dict)
    zip_yol: Path | None = None

    @property
    def sogmi(self) -> bool:
        return (self.quick_check == "ok" and self.integrity_check == "ok"
                and self.foreign_key_check == 0)

    @property
    def yuboriladigan(self) -> Path:
        """Telegramga ketadigan fayl — kerak bo'lsa ZIP."""
        return self.zip_yol or self.yol

    @property
    def hajm_mb(self) -> float:
        return self.yuboriladigan.stat().st_size / 1024 / 1024


def baza_yoli() -> Path:
    """Haqiqatda ishlatilayotgan SQLite fayl — taxmin emas, configdan."""
    from bot.config import settings

    url = settings.DATABASE_URL
    if "sqlite" not in url:
        raise RuntimeError(f"SQLite emas: {url}")
    return Path(url.split("///")[-1]).resolve()


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for bolak in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bolak)
    return h.hexdigest()


def _tekshir(yol: Path) -> tuple[str, str, int]:
    """Nusxa ustida quick_check / integrity_check / foreign_key_check."""
    ulanish = sqlite3.connect(f"file:{yol.as_posix()}?mode=ro", uri=True)
    try:
        quick = ulanish.execute("PRAGMA quick_check").fetchone()[0]
        butun = ulanish.execute("PRAGMA integrity_check").fetchone()[0]
        fk = len(ulanish.execute("PRAGMA foreign_key_check").fetchall())
        return quick, butun, fk
    finally:
        ulanish.close()


def _sanoq(yol: Path) -> dict:
    ulanish = sqlite3.connect(f"file:{yol.as_posix()}?mode=ro", uri=True)
    try:
        bor = {r[0] for r in ulanish.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        natija = {}
        for yorliq, jadval in ASOSIY_JADVALLAR:
            if jadval in bor:
                natija[yorliq] = ulanish.execute(
                    f"SELECT COUNT(*) FROM {jadval}").fetchone()[0]
        return natija
    finally:
        ulanish.close()


def _zip_qil(yol: Path) -> Path:
    """Katta bazani siqadi. Original nusxa TEGILMAYDI."""
    zip_yol = yol.with_suffix(".zip")
    with zipfile.ZipFile(zip_yol, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=6) as z:
        z.write(yol, arcname=yol.name)
    return zip_yol


def _yonaki_tozala(yol: Path) -> None:
    """Nusxa yonidagi bo'sh `-wal` / `-shm` fayllarni olib tashlaydi.

    Backupdan keyin butun ma'lumot `.db` ning ichida. Yonaki fayllar
    qolsa, Telegramga bitta `.db` ketadi-yu, odam uni ochganda SQLite
    «yo'qolgan WAL» deb ogohlantirishi mumkin.
    """
    for qoshimcha in ("-wal", "-shm"):
        yonaki = yol.with_name(yol.name + qoshimcha)
        try:
            if yonaki.exists() and yonaki.stat().st_size == 0 or (
                    qoshimcha == "-shm" and yonaki.exists()):
                yonaki.unlink()
        except OSError:                 # band bo'lsa — nusxaning o'zi joyida
            pass


def zaxira_yarat(katalog: Path | str = "backups",
                 manba: Path | None = None) -> Zaxira:
    """Snapshot yaratadi va uni tekshiradi.

    Faylga .env, token yoki server ma'lumotlari QO'SHILMAYDI — faqat
    bazaning o'zi ko'chiriladi.
    """
    manba = Path(manba) if manba else baza_yoli()
    if not manba.exists():
        raise FileNotFoundError(f"Baza topilmadi: {manba}")

    vaqt = datetime.now(TOSHKENT)
    katalog = Path(katalog)
    katalog.mkdir(parents=True, exist_ok=True)
    nishon = katalog / f"uzzehn_{vaqt:%Y-%m-%d_%H-%M}.db"

    # Manbaga FAQAT o'qish uchun ulanamiz — yozish imkoniyati yo'q.
    src = sqlite3.connect(f"file:{manba.as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(nishon.as_posix())
    try:
        src.backup(dst)                 # online backup API
        dst.commit()
    finally:
        dst.close()
        src.close()

    quick, butun, fk = _tekshir(nishon)
    zaxira = Zaxira(
        yol=nishon,
        hajm=nishon.stat().st_size,
        sha256=_sha256(nishon),
        vaqt=vaqt,
        quick_check=quick,
        integrity_check=butun,
        foreign_key_check=fk,
        jadvallar=_sanoq(nishon),
    )
    _yonaki_tozala(nishon)
    if zaxira.hajm / 1024 / 1024 > ENG_KATTA_MB:
        zaxira.zip_yol = _zip_qil(nishon)
    return zaxira


def fayl_nomi(zaxira: Zaxira) -> str:
    """Telegramda ko'rinadigan nom: UZZEHN_BACKUP_2026-09-20_15-30.db"""
    kengaytma = zaxira.yuboriladigan.suffix
    return f"UZZEHN_BACKUP_{zaxira.vaqt:%Y-%m-%d_%H-%M}{kengaytma}"


def izoh(zaxira: Zaxira) -> str:
    """Telegram caption."""
    j = zaxira.jadvallar
    return (
        "🗄 <b>UZZEHN — Database Backup</b>\n\n"
        f"🕐 Vaqt: {zaxira.vaqt:%Y-%m-%d %H:%M} (Toshkent)\n"
        f"👥 Users: {j.get('users', 0):,}\n"
        f"📚 Subjects: {j.get('subjects', 0):,}\n"
        f"📖 Topics: {j.get('topics', 0):,}\n"
        f"📝 Questions: {j.get('questions', 0):,}\n"
        f"💎 Subscriptions: {j.get('subscriptions', 0):,}\n"
        f"💾 Hajm: {zaxira.hajm_mb:.2f} MB\n"
        f"🔐 SHA256: <code>{zaxira.sha256}</code>\n"
        f"{'✅ Integrity: OK' if zaxira.sogmi else '❌ Integrity: XATO'}"
    ).replace(",", " ")


def hisobot(zaxira: Zaxira) -> str:
    """Ekranda ko'rinadigan to'liq hisobot."""
    qatorlar = [
        "📦 <b>Backup tayyor</b>\n",
        f"📄 Fayl: <code>{zaxira.yol.name}</code>",
        f"💾 Hajm: {zaxira.hajm / 1024 / 1024:.2f} MB",
        f"🕐 {zaxira.vaqt:%Y-%m-%d %H:%M:%S} (Toshkent)",
        f"🔐 <code>{zaxira.sha256}</code>\n",
        f"quick_check: <b>{zaxira.quick_check}</b>",
        f"integrity_check: <b>{zaxira.integrity_check}</b>",
        f"foreign_key_check: <b>{zaxira.foreign_key_check}</b>\n",
        "<b>Jadvallar:</b>",
    ]
    qatorlar += [f"• {nom}: {soni}" for nom, soni in zaxira.jadvallar.items()]
    if zaxira.zip_yol:
        qatorlar.append(f"\n🗜 ZIP: <code>{zaxira.zip_yol.name}</code> "
                        f"({zaxira.hajm_mb:.2f} MB)")
    return "\n".join(qatorlar)
