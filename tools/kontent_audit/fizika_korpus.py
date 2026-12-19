# -*- coding: utf-8 -*-
"""FIZIKA — MANBA KORPUSI (tungi tiklash uchun).

Diskdagi HAQIQIY fizika manba hujjatlaridan (PDF matn qatlami, DOCX)
bet darajasidagi matn yig'iladi. Har fayl uchun SHA-256 yoziladi —
keyin «qaysi fayl, qaysi bet» dalili o'zgarmas bo'lsin.

UZZEHN o'zi yasagan nashrlar (PREMIUM_INNOVA, 00_YUBORISH, mocktest
build) MANBA EMAS — ular korpusga kirmaydi, aks holda savol o'zini
o'zi «tasdiqlab» qo'yardi.

Natija (gitignore qilingan `data/` ichida):
  data/rebuild/fizika_korpus/sahifalar.jsonl   {fayl, oila, bet, matn}
  data/rebuild/fizika_korpus/fayllar.csv       fayl, oila, sha256, bet, belgi

    python tools/kontent_audit/fizika_korpus.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
ILDIZLAR = [
    ILDIZ / "mavzularboyicha" / "fizika",
    ILDIZ / "fanlar" / "fizika" / "INOVA",
]
# UZZEHN nashrlari va qoralamalar — manba emas.
CHIQARILADI = ("PREMIUM_INNOVA", "00_YUBORISH", "/build/", "\\build\\",
               "qayta_chizma", ".zaxira.", ".bak.", ".predelete.",
               ".golden.")


def oila(yol: Path) -> str:
    s = str(yol).replace("\\", "/")
    if "/fanlar/fizika/INOVA/" in s:
        return "INOVA_2023"
    if "Bo'limlar bo'yicha Nazorat testlar" in s:
        return "RUZIYEV_NAZORAT"
    if "Mavzular bo'yicha testlar" in s:
        return "RUZIYEV_MAVZU_30"
    if "Fizika Mock testlar" in s:
        return "RUZIYEV_MOCK"
    if "Ruziyev Akram" in s:
        return "RUZIYEV_KITOB"
    if "telegramdan" in s:
        return "TELEGRAM_TOPLAM"
    if "yillar bazalari" in s:
        return "DTM_YILLAR"
    if "/yangi/" in s:
        return "YANGI_TOPLAM"
    if "maktab darsliklari" in s:
        return "MAKTAB_DARSLIK"
    return "BOSHQA_MANBA"


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
# Formula (OMML) va rasm obyektlari matnda BELGI bilan qoladi:
#   ⟦<formula matni>⟧   — formula tuzilmasi (kasr, ildiz, daraja) matnda
#                         yo'qoladi, shuning uchun bunday variant «EXACT»
#                         bo'la olmaydi;
#   ⟦⟧                  — rasm/chizma.
# `norm()` bu qavslarni tashlaydi, formula ichidagi harf-raqam qoladi.
RASM_TEGLARI = {W + "drawing", W + "pict", W + "object"}


def _yur(el, bo: list) -> None:
    if el.tag in (M + "oMath", M + "oMathPara"):
        bo.append("⟦" + "".join(t.text or "" for t in el.iter(M + "t")) + "⟧")
        return
    if el.tag in RASM_TEGLARI:
        bo.append("⟦⟧")
        return
    if el.tag == W + "t" and el.text:
        bo.append(el.text)
    elif el.tag == W + "tab":
        bo.append(" ")
    elif el.tag == W + "br":
        bo.append("\n")
    for ch in el:
        _yur(ch, bo)


def docx_matn(yol: Path) -> str:
    """DOCX matni — paragraf va jadval katakchalari, tartib saqlanadi."""
    with zipfile.ZipFile(yol) as z:
        xml = z.read("word/document.xml")
    ildiz = ET.fromstring(xml)
    qatorlar = []
    for p in ildiz.iter(W + "p"):
        bo: list = []
        for ch in p:
            _yur(ch, bo)
        qatorlar.append("".join(bo))
    return "\n".join(qatorlar)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--chiqish", default="data/rebuild/fizika_korpus")
    a = p.parse_args(argv)
    import fitz

    chiq = Path(a.chiqish)
    chiq.mkdir(parents=True, exist_ok=True)
    fayllar = []
    for tomir in ILDIZLAR:
        for yol in sorted(tomir.rglob("*")):
            if yol.suffix.lower() not in (".pdf", ".docx"):
                continue
            if yol.name.startswith("~$"):
                continue
            s = str(yol)
            if any(x in s for x in CHIQARILADI):
                continue
            fayllar.append(yol)

    xesh_korildi: dict[str, str] = {}
    with open(chiq / "sahifalar.jsonl", "w", encoding="utf-8") as fj, \
            open(chiq / "fayllar.csv", "w", encoding="utf-8-sig",
                 newline="") as fc:
        w = csv.writer(fc, delimiter=";", lineterminator="\n")
        w.writerow(["fayl", "oila", "sha256", "bet", "belgi", "holat",
                    "nusxasi"])
        for i, yol in enumerate(fayllar, 1):
            nisbiy = str(yol.relative_to(ILDIZ)).replace("\\", "/")
            xesh = sha256(yol)
            nusxa = xesh_korildi.get(xesh, "")
            if not nusxa:
                xesh_korildi[xesh] = nisbiy
            betlar, belgi, holat = 0, 0, "OK"
            if nusxa:
                holat = "BAYT_NUSXA"   # aynan bir xil fayl — qayta o'qilmaydi
            else:
                try:
                    if yol.suffix.lower() == ".pdf":
                        with fitz.open(yol) as d:
                            betlar = d.page_count
                            for n, bet in enumerate(d, 1):
                                m = bet.get_text("text")
                                if m.strip():
                                    belgi += len(m)
                                    fj.write(json.dumps({
                                        "fayl": nisbiy, "oila": oila(yol),
                                        "bet": n, "matn": m},
                                        ensure_ascii=False) + "\n")
                    else:
                        m = docx_matn(yol)
                        betlar, belgi = 1, len(m)
                        fj.write(json.dumps({
                            "fayl": nisbiy, "oila": oila(yol), "bet": 0,
                            "matn": m}, ensure_ascii=False) + "\n")
                    if belgi == 0:
                        holat = "MATN_QATLAMI_YOQ"
                except Exception as e:  # noqa: BLE001
                    holat = f"OQILMADI:{type(e).__name__}"
            w.writerow([nisbiy, oila(yol), xesh, betlar, belgi, holat, nusxa])
            print(f"{i:>4}/{len(fayllar)} {holat:<18} {belgi:>9} {nisbiy[-70:]}",
                  flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
