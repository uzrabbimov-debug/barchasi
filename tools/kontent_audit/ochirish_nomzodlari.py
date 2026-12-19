# -*- coding: utf-8 -*-
"""O'CHIRISH NOMZODLARI — TAKLIF, o'chirish EMAS (53-, 54-, 74-band).

Har nomzod uchun KOD HAVOLASI tekshiriladi. «Ishlatilmayotganga
o'xshaydi» yetarli emas: `fanlar/tarix/telegram/` bayt-bayt nusxa
bo'lsa ham, `tools/qbank/tarix_5d_qa.py` uni QA manbasi sifatida
o'qiydi — ya'ni o'chirish QA quvurini buzadi.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

QIDIRILADIGAN = ("*.py", "*.js", "*.json", "*.md", "*.yml", "*.yaml", "*.html")


def kod_havolasi(ildiz: Path, yollar: list[str]) -> dict[str, list[str]]:
    """Papka yoki fayl nomi kodda uchraydimi. `rg` bo'lmasa `grep`."""
    natija: dict[str, list[str]] = {}
    # Faqat KOD papkalarida qidiramiz. Muhim: auditning O'Z chiqishlari
    # (`audit/*.json`) har yo'lni nomma-nom sanaydi — ular qidiruvga
    # kirsa HAMMASI «kod o'qiydi» bo'lib chiqadi va ro'yxat ma'nosiz
    # bo'ladi. Shuning uchun `.claude/`, `audit/` va `data/` chetda.
    KOD_PAPKALARI = ["bot", "webapp", "tools", "migrations", "scripts",
                     "tests", "spec", "product-docs", "docs"]
    mavjud = [d for d in KOD_PAPKALARI if (ildiz / d).is_dir()]
    papkalar = sorted({"/".join(y.split("/")[:3]) for y in yollar})
    for papka in papkalar:
        topilgan = []
        # `--include=*.py` shakli: `rg` bunday bayroqni bilmaydi va
        # `grep` uchun ikki bo'lakli `--include *.py` ham ishonchsiz,
        # shuning uchun `=` bilan yoziladi va faqat `grep` ishlatiladi.
        include = [f"--include={g}" for g in QIDIRILADIGAN]
        for buyruq in (["grep", "-rlF"] + include + [papka] + mavjud,):
            try:
                r = subprocess.run(
                    buyruq, cwd=str(ildiz), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=300)
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
            if r.returncode in (0, 1):
                topilgan = [l.strip().lstrip("./") for l in (r.stdout or "").splitlines()
                            if l.strip() and "__pycache__" not in l]
                break
        natija[papka] = topilgan
    return natija


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dublikatlar", required=True)
    p.add_argument("--ildiz", required=True)
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    d = json.load(io.open(a.dublikatlar, encoding="utf-8"))
    guruhlar = d["dublikat_guruhlari"]
    ildiz = Path(a.ildiz)

    # Har guruhda BITTA kanonik nusxa qoladi; qolganlari nomzod.
    # Kanonik tanlash: eng «asosiy» papkadagi (yo'li qisqa, manba
    # papkasiga yaqin) nusxa.
    nomzodlar: list[dict] = []
    for xesh, yollar in guruhlar.items():
        tartib = sorted(yollar, key=lambda y: (y.count("/"), len(y)))
        kanonik, qolgan = tartib[0], tartib[1:]
        for y in qolgan:
            nomzodlar.append({"yol": y, "kanonik": kanonik, "sha256": xesh[:16]})

    papka_nomzod = defaultdict(list)
    for n in nomzodlar:
        papka_nomzod["/".join(n["yol"].split("/")[:3])].append(n["yol"])

    print(f"nomzod fayl: {len(nomzodlar)}, papka: {len(papka_nomzod)}")
    print("kod havolalari tekshirilmoqda…", flush=True)
    havola = kod_havolasi(ildiz, [n["yol"] for n in nomzodlar])

    satrlar = [
        "# TARIX — O'CHIRISH NOMZODLARI (TAKLIF)",
        "",
        "> **HECH NARSA O'CHIRILMADI.** Bu ro'yxat 53-band bo'yicha",
        "> tayyorlangan taklif. Har qatorda `xavfsizmi` ustuni bor va u",
        "> faqat KOD HAVOLASI topilmagan papkalarda `HA` bo'ladi.",
        "> Egasining aniq ruxsatisiz o'chirish YO'Q (74-band).",
        "",
        "Nomzod — mazmuni BAYT-BAYT bir xil bo'lgan ortiqcha nusxa",
        "(SHA-256 bo'yicha). Har guruhdan bitta kanonik nusxa qoladi.",
        "",
        "| papka | ortiqcha nusxa | kodda havola | xavfsizmi | izoh |",
        "|---|---|---|---|---|",
    ]
    xavfsiz = shubhali = 0
    for papka in sorted(papka_nomzod, key=lambda k: -len(papka_nomzod[k])):
        fayllar = papka_nomzod[papka]
        havolalar = havola.get(papka, [])
        if havolalar:
            shubhali += len(fayllar)
            izoh = "kod o'qiydi: " + ", ".join(havolalar[:2])
            xavfsizmi = "YO'Q"
        else:
            xavfsiz += len(fayllar)
            izoh = "kodda havola topilmadi"
            xavfsizmi = "HA"
        satrlar.append(f"| `{papka}` | {len(fayllar)} | "
                       f"{len(havolalar)} | {xavfsizmi} | {izoh} |")

    satrlar += [
        "",
        f"**Jami ortiqcha nusxa:** {len(nomzodlar)}",
        f"**Kod havolasi YO'Q (nomzod):** {xavfsiz}",
        f"**Kod havolasi BOR (o'chirilmaydi):** {shubhali}",
        "",
        "## To'liq ro'yxat",
        "",
        "| ortiqcha nusxa | kanonik nusxa |",
        "|---|---|",
    ]
    for n in sorted(nomzodlar, key=lambda x: x["yol"])[:400]:
        satrlar.append(f"| `{n['yol']}` | `{n['kanonik']}` |")
    if len(nomzodlar) > 400:
        satrlar.append(f"| … yana {len(nomzodlar) - 400} ta | "
                       f"(to'liq ro'yxat `kontent_dublikatlari.json` da) |")

    Path(a.chiqish).write_text("\n".join(satrlar) + "\n", encoding="utf-8")
    print(f"xavfsiz nomzod: {xavfsiz}, kod o'qiydigan: {shubhali}")
    print(f"-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
