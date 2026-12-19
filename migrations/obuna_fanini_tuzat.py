# -*- coding: utf-8 -*-
"""Obuna fanini o'quvchi TURGAN faniga to'g'rilaydi.

    python -m migrations.obuna_fanini_tuzat --korish
    python -m migrations.obuna_fanini_tuzat --yoz
    python -m migrations.obuna_fanini_tuzat --qaytar

Ommaviy tuzatish hamma holatni yopmaydi — o'quvchi noto'g'ri fanda
turgan bo'lishi ham mumkin. Shuning uchun ikkita qo'l amali bor:

    python -m migrations.obuna_fanini_tuzat --royxat
    python -m migrations.obuna_fanini_tuzat --kim 8309493312 --fanga fizika --yoz

NEGA KERAK BO'LDI. `obunani_fanga_bogla` 05.09.2026 da hamma mavjud
obunani TARIXGA bog'lagan edi — o'sha paytdagi qaror shunday. Lekin
obunachilarning bir qismi fizikada o'qiyotgan edi: ular endi o'z
fanida qulf ko'rdi va «premium oling» xabarini oldi. Egasi shuni
06.09.2026 da aytdi.

QOIDA. `current_subject_id` — o'quvchi ATAYLAB tanlagan fan: fanni
almashtirish uchun «🔄 Fan» tugmasini bosish kerak. Shuning uchun u
obuna qaysi fanga berilganini ko'rsatadigan eng ishonchli dalil.

MATEMATIKA CHETLANADI. `current_subject_id` sukut bo'yicha 1
(matematika) edi, ya'ni «matematikada turibdi» bilan «hech qachon
tanlamagan» farqlanmaydi. Ularga tegilmaydi — noto'g'ri fanga
bog'lash to'lagan odamning kirishini yopadi.

XODIMLARGA TEGILMAYDI: ularning kirishi rolga bog'liq.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

QAYTARISH = Path(__file__).with_name("obuna_fanini_tuzat_qaytarish.json")

XODIM_ROLLARI = ("bosh_admin", "admin", "video", "mutaxassis", "expert")

# Sukut bo'yicha qiymat — tanlov dalili emas.
SUKUT_FAN = 1


def _baza() -> Path:
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def _nomuvofiqlar(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """Obunasi bir fanga, o'zi boshqa fanda turgan obunachilar."""
    belgi = ",".join("?" * len(XODIM_ROLLARI))
    return db.execute(
        f"SELECT id, tg_user_id, first_name, role, premium_subject_id, "
        f"current_subject_id FROM users "
        f"WHERE premium_until > ? "
        f"AND premium_subject_id IS NOT NULL "
        f"AND current_subject_id IS NOT NULL "
        f"AND current_subject_id != premium_subject_id "
        f"AND current_subject_id != ? "
        f"AND (role IS NULL OR role NOT IN ({belgi})) "
        f"ORDER BY current_subject_id",
        (datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
         SUKUT_FAN, *XODIM_ROLLARI)).fetchall()


def _fanlar(db: sqlite3.Connection) -> dict:
    return {i: n for i, n in db.execute(
        "SELECT id, name_uz_lat FROM subjects")}


def _hammasi(db: sqlite3.Connection) -> list[sqlite3.Row]:
    """Muddati o'tmagan barcha obunachi (xodimlardan tashqari).

    `_nomuvofiqlar` faqat ommaviy tuzatishga tushadiganlarni beradi;
    bu esa TO'LIQ ro'yxat — kimni qo'lda ko'chirish kerakligini
    ko'rish uchun (matematikada turganlar ham shu yerda).
    """
    belgi = ",".join("?" * len(XODIM_ROLLARI))
    return db.execute(
        f"SELECT id, tg_user_id, first_name, tg_username, role, "
        f"premium_until, premium_subject_id, current_subject_id FROM users "
        f"WHERE premium_until IS NOT NULL AND premium_until > ? "
        f"AND (role IS NULL OR role NOT IN ({belgi})) "
        f"ORDER BY premium_until DESC",
        (datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
         *XODIM_ROLLARI)).fetchall()


def _fan_idsi(db: sqlite3.Connection, matn: str) -> int | None:
    """`4`, `fizika`, `physics` → fan id. `barcha` → 0 (fan cheklovisiz)."""
    xom = (matn or "").strip().lower()
    if not xom:
        return None
    if xom in ("barcha", "hammasi", "0", "null"):
        return 0
    if xom.isdigit():
        r = db.execute("SELECT id FROM subjects WHERE id=?",
                       (int(xom),)).fetchone()
        return r[0] if r else None
    for fid, kod, nom in db.execute(
            "SELECT id, code, name_uz_lat FROM subjects"):
        nomlar = [(kod or "").lower(), (nom or "").lower()]
        if xom in nomlar or any(n.startswith(xom) for n in nomlar if n):
            return fid
    return None


def _qaytarishni_saqla(qatorlar) -> None:
    """O'zgaradigan yozuvlarning avvalgi holati — `--qaytar` uchun."""
    QAYTARISH.write_text(json.dumps({
        "sana": datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
        "foydalanuvchilar": [
            {"id": r["id"], "tg_user_id": r["tg_user_id"],
             "premium_subject_id": r["premium_subject_id"]}
            for r in qatorlar],
    }, ensure_ascii=False, indent=1), encoding="utf-8")


def _royxat_chiqar(qatorlar, fanlar: dict) -> None:
    print("%-13s%-20s%-12s%-14s%-14s%s" % (
        "tg_id", "ism", "tugashi", "obuna fani", "hozir turgan", "rol"))
    print("─" * 82)
    for r in qatorlar:
        obuna_id = r["premium_subject_id"]
        joriy_id = r["current_subject_id"]
        obuna = fanlar.get(obuna_id, "barcha fan") if obuna_id else "barcha fan"
        joriy = fanlar.get(joriy_id, "—") if joriy_id else "—"
        belgi = " (!)" if (obuna_id and joriy_id
                           and int(obuna_id) != int(joriy_id)) else ""
        nom = (r["first_name"] or "—")[:14]
        if r["tg_username"]:
            nom += " @" + r["tg_username"]
        print("%-13s%-20s%-12s%-14s%-14s%s%s" % (
            r["tg_user_id"], nom[:18], str(r["premium_until"])[:10],
            obuna[:12], joriy[:12], r["role"] or "—", belgi))
    print("\n(!) — obuna fani bilan o'quvchi turgan fan boshqa-boshqa: "
          "o'sha o'quvchi botni «yopiq» ko'radi.")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--korish", action="store_true")
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--qaytar", action="store_true")
    p.add_argument("--royxat", action="store_true",
                   help="hamma obunachi: obuna fani va turgan fani")
    p.add_argument("--kim", help="tg_id lar, vergul bilan: 111,222")
    p.add_argument("--fanga", help="`--kim` dagilarni shu fanga ko'chiradi "
                                   "(`barcha` — cheklovni olib tashlaydi)")
    a = p.parse_args()

    db = sqlite3.connect(str(_baza()))
    db.row_factory = sqlite3.Row

    if a.qaytar:
        if not QAYTARISH.exists():
            print("Qaytarish fayli yo'q:", QAYTARISH)
            return 1
        dump = json.loads(QAYTARISH.read_text(encoding="utf-8"))
        for q in dump["foydalanuvchilar"]:
            db.execute("UPDATE users SET premium_subject_id=? WHERE id=?",
                       (q["premium_subject_id"], q["id"]))
        db.commit()
        print("Qaytarildi:", len(dump["foydalanuvchilar"]))
        return 0

    fanlar = _fanlar(db)

    # ── to'liq ro'yxat ──
    if a.royxat:
        qatorlar = _hammasi(db)
        if not qatorlar:
            print("Muddati o'tmagan obunachi yo'q.")
            return 0
        print("Obunachilar: %d ta\n" % len(qatorlar))
        _royxat_chiqar(qatorlar, fanlar)
        print("\nBittalab tuzatish uchun:")
        print("  python -m migrations.obuna_fanini_tuzat "
              "--kim <tg_id> --fanga fizika --yoz")
        return 0

    # ── aniq odamlarni ko'chirish ──
    if a.kim or a.fanga:
        if not (a.kim and a.fanga):
            print("`--kim` va `--fanga` birga beriladi.")
            return 1
        yangi_fan = _fan_idsi(db, a.fanga)
        if yangi_fan is None:
            print("Fan topilmadi:", a.fanga)
            return 1

        idlar = {int(x) for x in a.kim.replace(" ", "").split(",") if x}
        qatorlar = [r for r in _hammasi(db) if r["tg_user_id"] in idlar]
        topilmadi = idlar - {r["tg_user_id"] for r in qatorlar}
        if topilmadi:
            print("Obunachilar orasida yo'q: %s"
                  % ", ".join(map(str, sorted(topilmadi))))
        if not qatorlar:
            return 1

        nom = fanlar.get(yangi_fan, "barcha fan") if yangi_fan else "barcha fan"
        print("«%s» ga ko'chiriladi: %d ta\n" % (nom, len(qatorlar)))
        _royxat_chiqar(qatorlar, fanlar)

        if not a.yoz:
            print("\n(--yoz berilmadi, o'zgartirilmadi)")
            return 0

        _qaytarishni_saqla(qatorlar)
        for r in qatorlar:
            db.execute("UPDATE users SET premium_subject_id=? WHERE id=?",
                       (yangi_fan or None, r["id"]))
        db.commit()
        print("\nYozildi: %d  ·  qaytarish: %s" % (len(qatorlar), QAYTARISH.name))
        return 0

    qatorlar = _nomuvofiqlar(db)
    if not qatorlar:
        print("Nomuvofiqlik yo'q.")
        return 0

    print("Obunasi noto'g'ri fanda: %d" % len(qatorlar))
    for r in qatorlar:
        print("  %-12s %-20s  %s  ->  %s" % (
            r["tg_user_id"], (r["first_name"] or "")[:20],
            fanlar.get(r["premium_subject_id"], "?"),
            fanlar.get(r["current_subject_id"], "?")))

    if not a.yoz:
        print("\n(--yoz berilmadi, o'zgartirilmadi)")
        return 0

    _qaytarishni_saqla(qatorlar)

    for r in qatorlar:
        db.execute("UPDATE users SET premium_subject_id=? WHERE id=?",
                   (r["current_subject_id"], r["id"]))
    db.commit()
    print("\nYozildi: %d  ·  qaytarish: %s" % (len(qatorlar), QAYTARISH.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
