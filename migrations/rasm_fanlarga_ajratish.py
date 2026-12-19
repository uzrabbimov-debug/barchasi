# -*- coding: utf-8 -*-
"""Rasm fayllarini fan papkalariga ajratish (Faza 4).

    data/qbank_v2_images/*.jpg
      -> data/qbank_v2_images/matematika/*.jpg
      -> data/qbank_v2_images/fizika/*.jpg

Nega: hozir 20 900 fayl bitta papkada. Uchinchi-to'rtinchi fan qo'shilganda
nomlar chalkashadi va fayl tizimi sekinlashadi.

TARTIB — bu yerda eng muhimi:

    nusxa ko'chirish -> tekshirish -> UPDATE + COMMIT -> asl faylni o'chirish

«Ko'chirish, keyin xato bo'lsa qaytarish» YARAMAYDI: 20 900 faylni ko'chirish
tranzaksiya emas, qaytarishning o'zi ham yiqilishi mumkin (disk to'ldi,
jarayon o'ldirildi), o'shanda baza ham, disk ham noaniq holatda qoladi.
Yuqoridagi tartibda eng yomon nosozlik «diskda takror fayl» bo'ladi —
baza HECH QACHON mavjud bo'lmagan faylga ishora qilmaydi.

QAYTA ISHGA TUSHIRILADI: yarim qolgan holatdan davom etadi.

Ishlatish:
    python migrations/rasm_fanlarga_ajratish.py            # quruq yurish
    python migrations/rasm_fanlarga_ajratish.py --apply
    python migrations/rasm_fanlarga_ajratish.py --tozala   # asl fayllarni o'chirish
"""
from __future__ import annotations

import argparse
import os
import shutil
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import subject as S  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
RASM_ILDIZ = ILDIZ / "data" / "qbank_v2_images"

# `_egasiz` — Faza 1 da ajratilgan, bazada yo'q fayllar. Tegilmaydi.
CHETLAB = {"_egasiz"} | S.papkalar()


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


def _normal(yol: str) -> str:
    """Windows `\\` va POSIX `/` — ikkalasi ham keladi."""
    return yol.replace("\\", "/")


def rejalar(conn: sqlite3.Connection) -> tuple[list[dict], list[str]]:
    """(ko'chiriladigan qatorlar, muammolar)."""
    reja: list[dict] = []
    muammo: list[str] = []

    for r in conn.execute(
        """SELECT id, subject_id, image_path FROM question_bank_v2
            WHERE image_path IS NOT NULL AND image_path <> ''"""):
        yol = _normal(str(r["image_path"]))
        nom = Path(yol).name

        if r["subject_id"] is None:
            muammo.append(f"id={r['id']}: subject_id bo'sh, rasm bor ({nom})")
            continue
        try:
            papka = S.papka(r["subject_id"])
        except S.NomalumFan as x:
            muammo.append(f"id={r['id']}: {x}")
            continue

        # Allaqachon fan papkasidami?
        qismlar = Path(yol).parts
        if papka in qismlar:
            continue

        reja.append({
            "id": r["id"],
            "nom": nom,
            "manba": RASM_ILDIZ / nom,
            "nishon": RASM_ILDIZ / papka / nom,
            "yangi_yol": f"data/qbank_v2_images/{papka}/{nom}",
        })
    return reja, muammo


def bajar(yoz: bool, tozala: bool) -> dict:
    conn = db()
    n = {"reja": 0, "muammo": [], "nusxa": 0, "mavjud": 0, "yoq": 0,
         "yangilandi": 0, "ochirildi": 0, "xatolar": []}
    try:
        reja, muammo = rejalar(conn)
        n["reja"] = len(reja)
        n["muammo"] = muammo
        if muammo:
            # `subject_id` bo'sh qator bo'lsa hech narsa ko'chirilmaydi:
            # noto'g'ri papkaga tushgan rasmni keyin topib bo'lmaydi.
            return n

        kerakli_joy = 0
        for x in reja:
            if x["manba"].exists():
                kerakli_joy += x["manba"].stat().st_size
        bosh = shutil.disk_usage(RASM_ILDIZ).free
        if kerakli_joy * 1.1 > bosh:
            n["xatolar"].append(
                f"disk joyi yetmaydi: kerak ~{kerakli_joy/1e9:.1f} GB, "
                f"bo'sh {bosh/1e9:.1f} GB")
            return n

        if not yoz:
            for x in reja:
                if x["nishon"].exists():
                    n["mavjud"] += 1
                elif not x["manba"].exists():
                    n["yoq"] += 1
            return n

        # ── 1-qadam: NUSXA ko'chirish (asl fayl joyida qoladi) ──
        for papka in S.papkalar():
            (RASM_ILDIZ / papka).mkdir(parents=True, exist_ok=True)

        for i, x in enumerate(reja, 1):
            if x["nishon"].exists():
                n["mavjud"] += 1
                continue
            if not x["manba"].exists():
                n["yoq"] += 1
                n["xatolar"].append(f"id={x['id']}: manba fayl yo'q ({x['nom']})")
                continue
            try:
                shutil.copy2(x["manba"], x["nishon"])
                n["nusxa"] += 1
            except OSError as e:
                n["xatolar"].append(f"id={x['id']}: nusxa xatosi {e}")
            if i % 2000 == 0:
                print(f"    nusxa: {i}/{len(reja)} …", flush=True)

        # ── 2-qadam: TEKSHIRISH (hajm bo'yicha) ──
        buzuq = []
        for x in reja:
            if not x["nishon"].exists():
                buzuq.append(f"id={x['id']}: nusxa yo'q ({x['nom']})")
            elif (x["manba"].exists()
                  and x["manba"].stat().st_size != x["nishon"].stat().st_size):
                buzuq.append(f"id={x['id']}: nusxa hajmi mos emas ({x['nom']})")
        if buzuq:
            n["xatolar"].extend(buzuq[:20])
            return n          # baza tegilmaydi, asl fayllar joyida

        # ── 3-qadam: UPDATE + COMMIT ──
        conn.executemany(
            "UPDATE question_bank_v2 SET image_path=? WHERE id=?",
            [(x["yangi_yol"], x["id"]) for x in reja])
        conn.commit()
        n["yangilandi"] = len(reja)

        # ── 4-qadam: asl fayllarni o'chirish (faqat --tozala bilan) ──
        if tozala:
            for x in reja:
                if x["manba"].exists() and x["nishon"].exists():
                    x["manba"].unlink()
                    n["ochirildi"] += 1
        return n
    finally:
        conn.close()


def tozalash(yoz: bool) -> dict:
    """Ildizdagi asl fayllarni o'chiradi — FAQAT tasdiqlangan nusxasi borlarni.

    Migratsiya rejasidan mustaqil ishlaydi: baza allaqachon yangi yo'lni
    ko'rsatayotgan bo'lsa reja bo'sh bo'ladi, lekin ildizdagi asl fayllar
    joyida turaveradi (ataylab — `--tozala` alohida, ongli qadam).

    Fayl o'chiriladi faqat: (a) fan papkasida ayni nomli nusxa bor,
    (b) nusxa hajmi bir xil, (c) bazada shu nusxaga ishora qiluvchi qator bor.
    """
    conn = db()
    n = {"nomzod": 0, "ochirildi": 0, "tegilmadi": 0, "sabablar": []}
    try:
        bazadagi = set()
        for r in conn.execute(
                "SELECT image_path FROM question_bank_v2 WHERE image_path IS NOT NULL"):
            bazadagi.add(_normal(str(r["image_path"])))

        for p in sorted(RASM_ILDIZ.iterdir()):
            if not p.is_file():
                continue
            n["nomzod"] += 1
            nusxalar = [RASM_ILDIZ / papka / p.name for papka in S.papkalar()]
            mos = None
            for c in nusxalar:
                if not c.exists():
                    continue
                nisbiy = f"data/qbank_v2_images/{c.parent.name}/{c.name}"
                if c.stat().st_size == p.stat().st_size and nisbiy in bazadagi:
                    mos = c
                    break
            if mos is None:
                n["tegilmadi"] += 1
                if len(n["sabablar"]) < 10:
                    n["sabablar"].append(
                        f"{p.name}: tasdiqlangan nusxa yo'q — qoldirildi")
                continue
            if yoz:
                p.unlink()
            n["ochirildi"] += 1
        return n
    finally:
        conn.close()


def holat() -> dict:
    conn = db()
    try:
        ildizda = len([f for f in RASM_ILDIZ.iterdir()
                       if f.is_file()]) if RASM_ILDIZ.exists() else 0
        fan_papkada = {p: len(list((RASM_ILDIZ / p).glob("*")))
                       for p in sorted(S.papkalar())
                       if (RASM_ILDIZ / p).exists()}
        bazada = {}
        for r in conn.execute(
            """SELECT subject_id, count(*) n FROM question_bank_v2
                WHERE image_path IS NOT NULL GROUP BY 1"""):
            bazada[r["subject_id"]] = r["n"]
        eski_yolli = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE image_path IS NOT NULL
                  AND replace(image_path, '\\', '/')
                      NOT LIKE 'data/qbank_v2_images/%/%'""").fetchone()[0]
        return {"ildizda": ildizda, "fan_papkada": fan_papkada,
                "bazada": bazada, "eski_yolli": eski_yolli}
    finally:
        conn.close()


def main() -> int:
    p = argparse.ArgumentParser(description="Rasmlarni fan papkalariga ajratish")
    p.add_argument("--apply", action="store_true", help="nusxa + UPDATE")
    p.add_argument("--tozala", action="store_true",
                   help="UPDATE dan keyin asl fayllarni o'chiradi")
    p.add_argument("--holat", action="store_true")
    a = p.parse_args()

    if a.tozala and not a.apply:
        n = tozalash(yoz=False)
        print("Tozalash — quruq yurish (--apply bilan bajariladi)")
        print(f"  ildizdagi fayl        : {n['nomzod']}")
        print(f"  o'chiriladi           : {n['ochirildi']}")
        print(f"  qoldiriladi           : {n['tegilmadi']}")
        for x in n["sabablar"]:
            print(f"    ! {x}")
        return 0

    if a.holat:
        h = holat()
        print(f"  ildizda fayl      : {h['ildizda']}")
        print(f"  fan papkalarida   : {h['fan_papkada']}")
        print(f"  bazada rasmli     : {h['bazada']}")
        print(f"  eski yo'lli qator : {h['eski_yolli']}")
        return 0

    if a.tozala and a.apply:
        n = tozalash(yoz=True)
        print("Tozalash BAJARILDI")
        print(f"  ildizdagi fayl : {n['nomzod']}")
        print(f"  o'chirildi     : {n['ochirildi']}")
        print(f"  qoldirildi     : {n['tegilmadi']}")
        for x in n["sabablar"]:
            print(f"    ! {x}")
        return 1 if n["tegilmadi"] else 0

    n = bajar(a.apply, False)
    print("Rejim:", "BAJARILDI" if a.apply else "quruq yurish (--apply bilan)")
    print(f"  ko'chiriladigan : {n['reja']}")
    print(f"  nusxa olindi    : {n['nusxa']}")
    print(f"  allaqachon bor  : {n['mavjud']}")
    print(f"  manba yo'q      : {n['yoq']}")
    print(f"  baza yangilandi : {n['yangilandi']}")
    print(f"  asl o'chirildi  : {n['ochirildi']}")
    for x in n["muammo"][:10]:
        print(f"    !! {x}")
    for x in n["xatolar"][:10]:
        print(f"    ! {x}")
    return 1 if (n["muammo"] or n["xatolar"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
