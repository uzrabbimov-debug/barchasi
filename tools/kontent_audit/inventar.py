# -*- coding: utf-8 -*-
"""KONTENT INVENTARI — loyihadagi manba fayllarni topib ro'yxatga oladi.

Nega alohida tool. Kontentning katta qismi `.gitignore` da (`fanlar/`,
`mavzularboyicha/`, `data/`, `materials/`, `mocktestlar/` …) — ya'ni
git tarixi undan bexabar. «Gitignored» esa «keraksiz» degani EMAS:
tarixning barcha darsliklari va Milliy sertifikat namunalari aynan
shu papkalarda turadi.

Bu skript HECH NARSANI o'zgartirmaydi va o'chirmaydi. U faqat:
  · faylni topadi,
  · SHA-256 xeshini oladi (bir xil fayl turli papkada — aniqlanadi),
  · fanni, turini va formatini taxmin qiladi,
  · JSONL manifest yozadi.

Xesh butun fayl bo'yicha olinadi: katta PDF larda ham bu bir martalik
narx, natija esa dublikatni ANIQ ko'rsatadi (nom bo'yicha taxmin emas).

Ishlatish (ASL REPO ildizidan O'QIYDI, unga YOZMAYDI):

    python tools/kontent_audit/inventar.py --ildiz E:/soxb/testyangiloyiha \
        --fan tarix --chiqish audit/tarix/inventar.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── Qidiriladigan papkalar ────────────────────────────────────────
# Chetlab o'tiladiganlar — kod va muhit. Kontent papkalari ATAYLAB
# chetlab o'tilmaydi (3-band: «bitta data papkasiga qaramagin»).
CHETLAB = {
    ".git", "venv", ".venv", "__pycache__", ".pytest_cache", "node_modules",
    ".mypy_cache", ".claude", "logs", ".ruff_cache", ".idea", ".vscode",
}

# Fan aniqlash — yo'l bo'yicha.
FAN_NAQSHLARI = (
    ("tarix", re.compile(r"(^|[/\\])(tarix|history)([/\\]|$)|tarix[_-]|[_-]tarix|history[_-]|tms", re.I)),
    ("fizika", re.compile(r"(^|[/\\])(fizika|physics)([/\\]|$)|fizika[_-]|inova", re.I)),
    ("matematika", re.compile(r"(^|[/\\])(matematika|math|idc|geometriya|stereometriya)([/\\]|$)|matematika[_-]|idc[_-]", re.I)),
    ("biologiya", re.compile(r"(^|[/\\])(biologiya|biology)([/\\]|$)|biologiya[_-]|bio[_-]ms", re.I)),
)

# Kontent turi — fayl nomi va yo'ldan. Tartib muhim: «javob kaliti»
# ham «test» so'zini o'z ichiga oladi, shuning uchun u BIRINCHI.
TUR_NAQSHLARI = (
    ("javob_kaliti", re.compile(r"javob|kalit|answer|\bkey\b", re.I)),
    ("mock", re.compile(r"mock|namuna|variant|ehtimoliy", re.I)),
    ("test", re.compile(r"test|savol|question|qbank|bank", re.I)),
    ("nazariya", re.compile(r"nazariya|theory|darslik|kitob|qollanma|qo'llanma|mundarija|dars", re.I)),
    ("taksonomiya", re.compile(r"taksonomiya|taxonomy|mavzu|topic|jadval|indeks|reyestr|sinf", re.I)),
)

MATN_FORMATLARI = {".json", ".jsonl", ".csv", ".tsv", ".md", ".txt", ".tex",
                   ".sql", ".yaml", ".yml", ".xml", ".html"}
JADVAL_FORMATLARI = {".xlsx", ".xls", ".xlsm", ".ods"}
HUJJAT_FORMATLARI = {".pdf", ".docx", ".doc", ".rtf", ".odt", ".pptx"}
RASM_FORMATLARI = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp",
                   ".tif", ".tiff"}
BAZA_FORMATLARI = {".db", ".sqlite", ".sqlite3"}

# Inventardan tashqarida qoladiganlar: kod artefaktlari va shriftlar.
KERAKSIZ_KENGAYTMA = {".pyc", ".pyo", ".pyd", ".so", ".dll", ".exe", ".whl",
                      ".lock", ".map", ".ttf", ".woff", ".woff2", ".eot",
                      ".aux", ".out", ".toc", ".synctex"}

# Xesh olinmaydigan chegara: bundan kattasi uchun xesh vaqti foydadan
# ortiq. Bunday fayl `xesh_yoq` bilan belgilanadi — jimgina o'tib
# ketilmaydi.
XESH_CHEGARASI = 512 << 20


def fan_aniqla(yol: str) -> str:
    for nom, naqsh in FAN_NAQSHLARI:
        if naqsh.search(yol):
            return nom
    return "?"


def tur_aniqla(yol: str, kengaytma: str) -> str:
    if kengaytma in RASM_FORMATLARI:
        return "rasm"
    if kengaytma in BAZA_FORMATLARI:
        return "baza"
    nom = Path(yol).name
    for tur, naqsh in TUR_NAQSHLARI:
        if naqsh.search(nom):
            return tur
    for tur, naqsh in TUR_NAQSHLARI:
        if naqsh.search(yol):
            return tur
    return "?"


def format_guruhi(kengaytma: str) -> str:
    if kengaytma in MATN_FORMATLARI:
        return "matn"
    if kengaytma in JADVAL_FORMATLARI:
        return "jadval"
    if kengaytma in HUJJAT_FORMATLARI:
        return "hujjat"
    if kengaytma in RASM_FORMATLARI:
        return "rasm"
    if kengaytma in BAZA_FORMATLARI:
        return "baza"
    return "boshqa"


def xesh(yol: Path, blok: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        while True:
            bolak = f.read(blok)
            if not bolak:
                break
            h.update(bolak)
    return h.hexdigest()


def yur(ildiz: Path, fan_filtri: Optional[str], xeshla: bool):
    for bosh, papkalar, fayllar in os.walk(ildiz):
        papkalar[:] = [p for p in papkalar if p not in CHETLAB]
        for nom in fayllar:
            tola = Path(bosh) / nom
            try:
                nisbiy = str(tola.relative_to(ildiz)).replace("\\", "/")
            except ValueError:
                continue
            kengaytma = tola.suffix.lower()
            if kengaytma in KERAKSIZ_KENGAYTMA:
                continue
            fan = fan_aniqla(nisbiy)
            if fan_filtri and fan != fan_filtri:
                continue
            try:
                hajm = tola.stat().st_size
            except OSError as e:
                yield {"yol": nisbiy, "fan": fan, "xato": str(e)}
                continue
            qator = {
                "yol": nisbiy,
                "nom": nom,
                "fan": fan,
                "tur": tur_aniqla(nisbiy, kengaytma),
                "kengaytma": kengaytma,
                "format": format_guruhi(kengaytma),
                "hajm": hajm,
            }
            if xeshla:
                if hajm == 0:
                    qator["holat"] = "BOSH_FAYL"
                elif hajm > XESH_CHEGARASI:
                    qator["xesh_yoq"] = "juda_katta"
                else:
                    try:
                        qator["sha256"] = xesh(tola)
                    except OSError as e:
                        qator["xato"] = str(e)
            yield qator


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ildiz", required=True, help="asl repo ildizi (faqat O'QILADI)")
    p.add_argument("--fan", default=None,
                   help="tarix | fizika | matematika | biologiya (bo'sh — hammasi)")
    p.add_argument("--chiqish", required=True)
    p.add_argument("--xeshsiz", action="store_true",
                   help="tez, lekin dublikat topilmaydi")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz).resolve()
    if not ildiz.is_dir():
        print(f"XATO: {ildiz} papka emas")
        return 2

    chiqish = Path(a.chiqish)
    chiqish.parent.mkdir(parents=True, exist_ok=True)

    soni = 0
    with open(chiqish, "w", encoding="utf-8") as f:
        for qator in yur(ildiz, a.fan, not a.xeshsiz):
            f.write(json.dumps(qator, ensure_ascii=False) + "\n")
            soni += 1
            if soni % 2000 == 0:
                print(f"  … {soni}", flush=True)
    print(f"{soni} fayl -> {chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
