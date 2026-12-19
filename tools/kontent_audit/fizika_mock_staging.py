# -*- coding: utf-8 -*-
"""FIZIKA MOCK — TEXNIK TIKLASH (STAGING), MAZMUN O'ZGARMAYDI.

11 ta qurilgan UZZEHN mock bazada yo'q edi (`ACTIVATABLE_AFTER_TECH_FIX`).
Bu modul ularni production bazaga EMAS, lokal staging paketiga
tayyorlaydi va botning O'Z kalit parseri bilan tekshiradi:

  bot_kaliti.md  --kalitlarni_ajrat-->  45 slot (MS_STRUKTURA)
  build/yechimlar.py                    Y-1/Y-2 harflari aynan tengmi
  build/savollar.py                     45 savol bormi
  *_savollar.pdf / *_yechim.pdf / *_qolda.pdf   ochiladi, render bo'ladi

Savol, variant va kalit matniga tegilmaydi — staging JSON ga
`bot_kaliti.md` dagi kalit bloki SO'ZMA-SO'Z yoziladi va SHA-256 bilan
bog'lanadi. README dagi «fan o'qituvchisi hal qilishi kerak» bandlari
mockni to'xtatmaydi, lekin `ekspert_bayroqlari` ustuniga chiqadi.

Natija: data/rebuild/fizika_mock_staging/{MOCK}.json + staging.db
(gitignore qilingan `data/` ichida).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

ILDIZ = Path("E:/soxb/testyangiloyiha")
MOCK = ILDIZ / "fanlar/fizika/mocktest"
BAZA = ILDIZ / "data/ai_ustoz.db"
STAGING = Path("data/rebuild/fizika_mock_staging")
MAQSAD = 50


def _xesh(y: Path) -> str:
    return hashlib.sha256(y.read_bytes()).hexdigest() if y.exists() else ""


def _modul(y: Path, nom: str):
    """build/*.py dan bitta o'zgaruvchini o'qiydi (lokal, o'zimiz yozgan fayl)."""
    muhit: dict = {"__file__": str(y), "__name__": "mock_build"}
    exec(compile(y.read_text(encoding="utf-8"), str(y), "exec"), muhit)  # noqa: S102
    return muhit.get(nom)


def readme_bayroqlari() -> dict[str, list[str]]:
    """README: «Fan oʻqituvchisi hal qilishi kerak» jadvali (mock -> №)."""
    matn = (MOCK / "README.md").read_text(encoding="utf-8")
    bosh = matn.find("hal qilishi kerak")
    oxir = matn.find("**Muallif kaliti xato", bosh)
    bayroq: dict[str, list[str]] = {}
    for m in re.finditer(r"^\|\s*(\d{2})\s*\|\s*([\w\-]+)\s*\|\s*(.+?)\s*\|\s*$",
                         matn[bosh:oxir], re.M):
        bayroq.setdefault(m.group(1), []).append(f"№{m.group(2)}: {m.group(3)}")
    return bayroq


def mock_staging(gaps: list[dict]) -> tuple[list[dict], dict]:
    import fitz
    from bot.services.mock import mock_engine as me
    from bot.services.mock.mock_store import MS_STRUKTURA

    STAGING.mkdir(parents=True, exist_ok=True)
    bayroq = readme_bayroqlari()
    c = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    sdb = sqlite3.connect(STAGING / "staging.db")
    sdb.executescript("""
        DROP TABLE IF EXISTS staging_mock;
        DROP TABLE IF EXISTS staging_mock_slot;
        CREATE TABLE staging_mock (nom TEXT PRIMARY KEY, fan TEXT, tuzilma TEXT,
            vaqt_daqiqa INT, kalit_bloki TEXT, kalit_sha256 TEXT,
            savollar_pdf_sha256 TEXT, yechim_pdf_sha256 TEXT, holat TEXT);
        CREATE TABLE staging_mock_slot (nom TEXT, slot INT, tur TEXT, ball TEXT,
            answer_key TEXT, PRIMARY KEY (nom, slot));
    """)
    qatorlar, sanoq = [], {"VALID_NOW": 0, "TECH_READY_STAGING": 0,
                           "TECH_FIX_FAILED": 0, "EXPERT_PENDING": 0,
                           "INVALID": 0, "DUPLICATE": 0}
    for g in gaps:
        q = dict(g)
        q.update({"texnik_tekshiruv": "", "slot_soni": "", "savol_soni_build": "",
                  "y_harflar_yechimga_mos": "", "pdf_holati": "",
                  "kalit_sha256": "", "staging_fayl": "", "ekspert_bayroqlari": "",
                  "final_holat": "", "bazaga_yozildimi": "YO'Q", "nashr_qilindimi": "YO'Q"})
        if g["tur"] == "QURILGAN_MOCK":
            d = MOCK / g["nomzod"]
            raqam = g["nomzod"].split("_")[-1]
            xato = []
            bk = d / "bot_kaliti.md"
            blok = ""
            if bk.exists():
                m = re.search(r"```\s*\n(.*?)\n```", bk.read_text(encoding="utf-8"), re.S)
                blok = m.group(1).strip() if m else ""
            if not blok:
                xato.append("BOT_KALITI_BLOKI_YOQ")
            ajr = me.kalitlarni_ajrat(blok)
            slotlar = []
            for i, (tur, ball) in enumerate(MS_STRUKTURA, 1):
                slotlar.append((i, tur, ball, me.kalitni_yig(ajr, i, tur)))
            bosh = [i for i, *_x, k in slotlar if not k]
            if bosh:
                xato.append(f"KALITSIZ_SLOT:{','.join(map(str, bosh))}")
            yech = _modul(d / "build/yechimlar.py", "YECHIMLAR") or {}
            farq, bayroqli = [], []
            belgilangan = {re.match(r"№(\w+)", x).group(1)
                           for x in bayroq.get(raqam, [])}
            for i, tur, _b, k in slotlar:
                y = yech.get(i, {})
                if tur in ("Y-1", "Y-2"):
                    yh = (y.get("kalit") or "").strip()[:1].upper()
                    if yh == "⚠" and str(i) in belgilangan and k:
                        # README: «to'g'ri javob variantlarda yo'q» — bot
                        # kalitida muallif harfi ATAYIN qoldirilgan. Bu
                        # texnik nosozlik emas, ekspert bayrog'i.
                        bayroqli.append(f"{i}:bot={k}/yechim=⚠")
                    elif not k or yh != k:
                        farq.append(f"{i}:{k}/{yh}")
                else:
                    if not (y.get("a") and k):
                        farq.append(f"{i}:ochiq_bo'sh")
            if farq:
                xato.append("YECHIMGA_MOS_EMAS:" + ",".join(farq[:6]))
            savollar = _modul(d / "build/savollar.py", "SAVOLLAR") or []
            if len(savollar) != 45:
                xato.append(f"SAVOL_SONI:{len(savollar)}")
            pdf_h = []
            shalar = {}
            for tur_ in ("savollar", "yechim", "qolda"):
                y = d / f"UZZEHN_Fizika_MOCK-{raqam}_{tur_}.pdf"
                try:
                    with fitz.open(y) as doc:
                        pm = doc[0].get_pixmap(matrix=fitz.Matrix(0.2, 0.2))
                        ok = doc.page_count > 0 and pm.width > 0
                    pdf_h.append(f"{tur_}:{'OK' if ok else 'RENDER_XATO'}")
                    shalar[tur_] = _xesh(y)
                    if not ok:
                        xato.append(f"PDF_{tur_}_RENDER")
                except Exception:
                    pdf_h.append(f"{tur_}:YOQ")
                    xato.append(f"PDF_{tur_}_YOQ")
            holat = "TECH_READY_STAGING" if not xato else "TECH_FIX_FAILED"
            ksha = hashlib.sha256(blok.encode("utf-8")).hexdigest()
            if holat == "TECH_READY_STAGING":
                paket = {
                    "nom": f"UZZEHN Fizika MOCK-{raqam}", "fan": "fizika",
                    "tuzilma": "MS_STRUKTURA (45 topshiriq, 100 ball)",
                    "vaqt_daqiqa": 150, "kalit_bloki": blok, "kalit_sha256": ksha,
                    "slotlar": [{"slot": i, "tur": t, "ball": b, "answer_key": k}
                                for i, t, b, k in slotlar],
                    "pdf_sha256": shalar,
                    "ekspert_bayroqlari": bayroq.get(raqam, []),
                    "eslatma": "STAGING — production bazaga yozilmagan, nashr qilinmagan",
                }
                y = STAGING / f"{g['nomzod']}.json"
                y.write_text(json.dumps(paket, ensure_ascii=False, indent=1), encoding="utf-8")
                sdb.execute("insert into staging_mock values (?,?,?,?,?,?,?,?,?)",
                            (paket["nom"], "fizika", paket["tuzilma"], 150, blok, ksha,
                             shalar.get("savollar", ""), shalar.get("yechim", ""), holat))
                sdb.executemany("insert into staging_mock_slot values (?,?,?,?,?)",
                                [(paket["nom"], i, t, b_, k) for i, t, b_, k in slotlar])
                q["staging_fayl"] = str(y).replace("\\", "/")
            sanoq[holat] += 1
            q.update({"texnik_tekshiruv": " ".join(xato) or "HAMMASI_OTDI",
                      "slot_soni": sum(1 for *_x, k in slotlar if k),
                      "savol_soni_build": len(savollar),
                      "y_harflar_yechimga_mos": ("HA" if not farq and not bayroqli else
                                                 "HA (README bayrog'idagi ⚠ slotlardan tashqari: "
                                                 + ", ".join(bayroqli) + ")" if not farq
                                                 else "YO'Q"),
                      "pdf_holati": " ".join(pdf_h), "kalit_sha256": ksha,
                      "ekspert_bayroqlari": " | ".join(bayroq.get(raqam, [])),
                      "final_holat": holat})
        elif g["holat"] == "VALID_NOW":
            r = c.execute("select id, is_published from mock_tests where slug=?",
                          (g["nomzod"],)).fetchone()
            n = c.execute("select count(*) from mock_test_items where mock_id=?",
                          (r[0],)).fetchone()[0] if r else 0
            ok = bool(r and r[1] and n)
            q.update({"texnik_tekshiruv": f"bazada nashrda, {n} slot" if ok else "QAYTA TEKSHIR",
                      "slot_soni": n, "final_holat": "VALID_NOW" if ok else "TECH_FIX_FAILED"})
            sanoq["VALID_NOW" if ok else "TECH_FIX_FAILED"] += 1
        elif g["holat"] == "ACTIVATABLE_AFTER_EXPERT":
            q["final_holat"] = "EXPERT_PENDING"
            sanoq["EXPERT_PENDING"] += 1
        else:
            q["final_holat"] = g["holat"]
            sanoq[g["holat"]] = sanoq.get(g["holat"], 0) + 1
        qatorlar.append(q)
    sdb.commit()
    sdb.close()
    aktiv = sanoq["VALID_NOW"] + sanoq["TECH_READY_STAGING"] + sanoq["EXPERT_PENDING"]
    metrika = {
        "MOCK_VALID_NOW": sanoq["VALID_NOW"],
        "MOCK_TECH_FIXED": sanoq["TECH_READY_STAGING"],
        "MOCK_TECH_FIX_FAILED": sanoq["TECH_FIX_FAILED"],
        "MOCK_EXPERT_PENDING": sanoq["EXPERT_PENDING"],
        "MOCK_INVALID": sanoq["INVALID"],
        "REAL_GAP_TO_50": max(0, MAQSAD - aktiv - sanoq["TECH_FIX_FAILED"]),
        "MOCK_EXPERT_FLAGGED_TECH_READY": sum(
            1 for q in qatorlar if q["final_holat"] == "TECH_READY_STAGING"
            and q["ekspert_bayroqlari"]),
    }
    return qatorlar, metrika
