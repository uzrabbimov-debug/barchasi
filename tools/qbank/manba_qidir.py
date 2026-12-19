# -*- coding: utf-8 -*-
"""Fizika manbalaridan qism mavzuga oid savollarni qidiradi.

Maqsad: muallif misoli yozishdan OLDIN mavjud to'plamlarda mos savol
bor-yo'qligini tekshirish. 133 qism mavzu qolgani uchun qayta ishlatiladi.

Qo'llab-quvvatlanadi:
  * `.pdf` — `pdftotext` orqali (skanerlangan fayllar avtomatik o'tkaziladi)
  * `.docx` — `docx_extract` orqali

Ishlatish:
    python tools/qbank/manba_qidir.py --kalit "ko'chish" "traektoriya" \
        --chiqar natija.json
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docx_extract as D  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
FIZIKA = ILDIZ / "mavzularboyicha" / "fizika"

# Savol boshi: "12. " yoki "12) "
SAVOL = re.compile(r"(?m)^\s*(\d{1,3})\s*[.)]\s+")
# Kamida uchta variant belgisi bo'lsa — bu test savoli
VARIANT = re.compile(r"[A-E]\s*\)")


def matn_pdf(yol: Path) -> str:
    """PDF matni. Skanerlangan bo'lsa bo'sh satr qaytadi."""
    try:
        xom = subprocess.run(["pdftotext", str(yol), "-"],
                             capture_output=True, timeout=180).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return xom.decode("utf-8", "replace")


def matn_docx(yol: Path) -> str:
    try:
        return "\n".join(m for m, _ in D.paragraflar(yol))
    except Exception:
        return ""


def matn(yol: Path) -> str:
    if yol.suffix.lower() == ".pdf":
        return matn_pdf(yol)
    if yol.suffix.lower() == ".docx":
        return matn_docx(yol)
    return ""


def savollar(xom: str) -> list[tuple[int, str]]:
    """Matnni raqamlangan savollarga bo'ladi."""
    xom = D.normalize(xom.replace("`", "'"))
    bolaklar, natija = SAVOL.split(xom), []
    # split natijasi: [oldi, raqam, matn, raqam, matn, ...]
    for i in range(1, len(bolaklar) - 1, 2):
        raqam, tana = bolaklar[i], " ".join(bolaklar[i + 1].split())
        if len(VARIANT.findall(tana[:600])) >= 3:
            natija.append((int(raqam), tana[:600]))
    return natija


def qidir(fayllar: list[Path], kalitlar: list[str],
          istisno: list[str] | None = None) -> list[dict]:
    """Kalit so'zlaridan biri uchraydigan test savollarini qaytaradi."""
    istisno = [i.lower() for i in (istisno or [])]
    topilgan = []
    for f in fayllar:
        xom = matn(f)
        if len(xom.strip()) < 500:
            continue                       # skanerlangan yoki bo'sh
        for raqam, tana in savollar(xom):
            past = tana.lower()
            if not any(k.lower() in past for k in kalitlar):
                continue
            if any(i in past for i in istisno):
                continue
            topilgan.append({"fayl": f.name, "raqam": raqam, "matn": tana})
    return topilgan


def manbalar() -> list[Path]:
    """Fizika papkasidagi barcha o'qiladigan manbalar."""
    return sorted(y for y in FIZIKA.rglob("*")
                  if y.suffix.lower() in (".pdf", ".docx")
                  and not y.name.startswith("~$"))


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika manbalaridan savol qidirish")
    p.add_argument("--kalit", nargs="+", required=True)
    p.add_argument("--istisno", nargs="*", default=[])
    p.add_argument("--fayl", nargs="*", default=[],
                   help="faqat shu fayllar (nom bo'lagi)")
    p.add_argument("--chiqar", default=None)
    a = p.parse_args()

    fayllar = manbalar()
    if a.fayl:
        fayllar = [f for f in fayllar if any(x.lower() in f.name.lower()
                                             for x in a.fayl)]
    natija = qidir(fayllar, a.kalit, a.istisno)
    print(f"Tekshirilgan fayllar: {len(fayllar)}, topilgan savollar: {len(natija)}")
    for r in natija:
        print(f"\n--- {r['fayl'][:46]} #{r['raqam']}")
        print("   ", r["matn"][:260])
    if a.chiqar:
        Path(a.chiqar).write_text(
            json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nYozildi: {a.chiqar}")


if __name__ == "__main__":
    main()
