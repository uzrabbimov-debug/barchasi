# -*- coding: utf-8 -*-
"""Matematika korpusining o'zgarmaganini isbotlaydigan etalon.

Fizika qo'shilishi matematikaga tegmasligi kerak (foydalanuvchi talabi
2026-08-13: «matematika test tuzish qoidlari saqlansin»). Bu vosita ish
boshlanishidan oldin etalon oladi va ish oxirida uni qayta tekshiradi.

Nima yozib olinadi:
  - `render.PREAMBLE` satrining nazorat summasi (fizika makroslari sizib
    o'tmasligi uchun)
  - 10 namunaviy matematika savolining render natijasi (JPEG sha256).
    Render deterministik ekani tekshirilgan: bir xil kirish -> bir xil bayt.
  - `bank_to_bot.nomzodlar()` matematika uchun qaytaradigan `id` to'plami
  - Jadval qator sanoqlari

Ishlatish:
    python tools/qbank/matematika_etalon.py yoz    <fayl>   # etalon olish
    python tools/qbank/matematika_etalon.py tekshir <fayl>  # solishtirish
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))          # tools/qbank
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # tools/ — bank_to_bot

DB_PATH = Path("data/ai_ustoz.db")

# Matematika fanlari: 1 = Matematika, 3 = Matematika (Milliy Sertifikat)
MATH_SUBJECTS = (1, 3)

# Namuna soni. Har xil turdagi savol tanlanadi (oddiy, tikz, rasm) —
# preambula o'zgarsa qaysi tur buzilganini ko'rsatadi.
NAMUNA = 10


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    return conn


def _sha(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def preamble_normal(preamble: str) -> str:
    """Preambulani mashinaga bog'liq bo'lmagan ko'rinishga keltiradi.

    `render.py` `\\graphicspath` ga loyiha ildizining ABSOLYUT yo'lini yozadi.
    Xom holicha nazorat summasi olinsa, etalon boshqa kompyuterda (yoki boshqa
    papkaga klon qilinganda) yolg'ondan «o'zgargan» bo'lib chiqadi.
    """
    ildiz = Path(__file__).resolve().parents[2].as_posix()
    return preamble.replace(ildiz, "<LOYIHA_ILDIZI>")


def namunalar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Turlar bo'yicha barqaror tanlov: `id` bo'yicha tartiblangan, deterministik.

    `figure_kind` bo'yicha guruhlanadi — preambula o'zgarishi eng avval
    TikZ savollariga uriladi, shuning uchun ular albatta namunaga tushsin.
    """
    tanlangan: list[sqlite3.Row] = []
    for kind in ("none", "tikz", "cropped"):
        ulush = NAMUNA // 2 if kind == "tikz" else NAMUNA // 3
        rows = conn.execute(
            """SELECT q.id, q.latex_body, q.figure_kind
                 FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
                WHERE t.subject_id IN (?, ?)
                  AND q.figure_kind = ?
                  AND q.latex_body IS NOT NULL AND q.latex_body <> ''
                ORDER BY q.id LIMIT ?""",
            MATH_SUBJECTS + (kind, ulush),
        ).fetchall()
        tanlangan.extend(rows)
    return tanlangan[:NAMUNA]


def bot_tanlovi(conn: sqlite3.Connection) -> dict:
    """Botga yetkazilgan matematika savollari + hali ko'chirilmagan nomzodlar.

    Ikkalasi ham kerak:
      - `yetkazilgan` — `tests` da bankdan kelgan qatorlar. Bu foydalanuvchi
        haqiqatan ko'radigan to'plam; u kamayib qolsa mahsulot buziladi.
      - `nomzod` — `nomzodlar()` hali ko'chirilmaganlarni qaytaradi. Bugun 0
        (hammasi ko'chirilgan), shuning uchun yolg'iz o'zi hech narsani
        isbotlamaydi — filtr o'zgarsa bu son ko'tariladi va farq ko'rinadi.
    """
    import bank_to_bot as B  # noqa: E402  (tools/ ildizida emas, kech import)

    yetkazilgan = [
        int(r["id"]) for r in conn.execute(
            """SELECT CAST(substr(x.source, 6) AS INTEGER) id
                 FROM tests x
                 JOIN question_bank_v2 q ON q.id = CAST(substr(x.source, 6) AS INTEGER)
                 JOIN topics t ON t.id = q.topic_id
                WHERE x.source LIKE 'bank:%' AND t.subject_id IN (?, ?)
                ORDER BY 1""", MATH_SUBJECTS)
    ]

    nomzod = []
    for subject_id in MATH_SUBJECTS:
        try:
            nomzod.extend(int(r["id"]) for r in B.nomzodlar(conn, subject_id, None))
        except Exception as xato:          # noqa: BLE001
            return {"xato": f"{type(xato).__name__}: {xato}"}
    nomzod.sort()

    return {
        "yetkazilgan_soni": len(yetkazilgan),
        "yetkazilgan_sha": _sha(json.dumps(yetkazilgan)),
        "nomzod_soni": len(nomzod),
        "nomzod_sha": _sha(json.dumps(nomzod)),
    }


def sanoqlar(conn: sqlite3.Connection) -> dict:
    q = conn.execute(
        """SELECT count(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
            WHERE t.subject_id IN (?, ?)""", MATH_SUBJECTS).fetchone()[0]
    m = conn.execute(
        """SELECT count(*) FROM method_types m JOIN topics t ON t.id = m.topic_id
            WHERE t.subject_id IN (?, ?)""", MATH_SUBJECTS).fetchone()[0]
    tests = conn.execute("SELECT count(*) FROM tests").fetchone()[0]
    return {"savollar": q, "usullar": m, "tests": tests}


def yigish() -> dict:
    """Etalonni yig'adi. Render eng uzun qadam — 10 ta xelatex chaqiruvi."""
    import render as R  # noqa: E402

    conn = db()
    try:
        normal = preamble_normal(R.PREAMBLE)
        natija = {
            "preamble_sha": _sha(normal),
            "preamble_uzunlik": len(normal),
            "preamble_matn": normal,   # Faza 5 refaktorini bayt-baytiga solishtirish uchun
            "sanoqlar": sanoqlar(conn),
            "bot_tanlovi": bot_tanlovi(conn),
            "namunalar": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            for row in namunalar(conn):
                yol = Path(tmp) / f"{row['id']}.jpg"
                try:
                    R.render_question(row["latex_body"], yol)
                    jpeg_sha = _sha(yol.read_bytes())
                    xato = None
                except Exception as e:     # noqa: BLE001
                    jpeg_sha, xato = None, f"{type(e).__name__}: {e}"
                natija["namunalar"].append({
                    "id": row["id"],
                    "figure_kind": row["figure_kind"],
                    "latex_sha": _sha(row["latex_body"]),
                    "jpeg_sha": jpeg_sha,
                    "xato": xato,
                })
        return natija
    finally:
        conn.close()


def _farqlar(etalon: dict, hozir: dict) -> list[str]:
    f: list[str] = []
    if etalon["preamble_sha"] != hozir["preamble_sha"]:
        f.append("PREAMBLE o'zgargan — matematika renderi xavf ostida")
    for kalit in ("savollar", "usullar", "tests"):
        a, b = etalon["sanoqlar"][kalit], hozir["sanoqlar"][kalit]
        if a != b:
            f.append(f"sanoq '{kalit}': {a} -> {b}")
    if etalon["bot_tanlovi"] != hozir["bot_tanlovi"]:
        f.append(f"bot tanlovi: {etalon['bot_tanlovi']} -> {hozir['bot_tanlovi']}")
    eski = {n["id"]: n for n in etalon["namunalar"]}
    for n in hozir["namunalar"]:
        e = eski.get(n["id"])
        if e is None:
            f.append(f"namuna {n['id']} etalonda yo'q")
        elif e["jpeg_sha"] != n["jpeg_sha"]:
            f.append(f"namuna {n['id']} ({n['figure_kind']}) render natijasi o'zgargan")
    return f


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("yoz", "tekshir"):
        print(__doc__)
        return 1
    buyruq, fayl = argv[0], Path(argv[1])

    hozir = yigish()
    if buyruq == "yoz":
        fayl.parent.mkdir(parents=True, exist_ok=True)
        fayl.write_text(json.dumps(hozir, ensure_ascii=False, indent=2), encoding="utf-8")
        n = hozir["namunalar"]
        print(f"Etalon yozildi: {fayl}")
        print(f"  preamble sha : {hozir['preamble_sha'][:16]}")
        print(f"  sanoqlar     : {hozir['sanoqlar']}")
        print(f"  bot tanlovi  : {hozir['bot_tanlovi']}")
        print(f"  namunalar    : {len(n)} ta, "
              f"{sum(1 for x in n if x['jpeg_sha'])} tasi render bo'ldi")
        for x in n:
            if x["xato"]:
                print(f"    ! {x['id']}: {x['xato'][:90]}")
        return 0

    etalon = json.loads(fayl.read_text(encoding="utf-8"))
    farq = _farqlar(etalon, hozir)
    if not farq:
        print("MATEMATIKA O'ZGARMAGAN — etalon bilan to'liq mos")
        return 0
    print("MATEMATIKA O'ZGARGAN:")
    for x in farq:
        print(f"  - {x}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
