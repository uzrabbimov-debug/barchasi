# -*- coding: utf-8 -*-
"""Ko'chirish REJASI — eski yo'l → yangi yo'l jadvali. Diskka tegmaydi.

Bu skript hech narsani ko'chirmaydi, nusxalamaydi va o'chirmaydi.
U faqat O'QIYDI va har fayl uchun qaror yozadi:

    current_path  subject  category  status  target_path  action  duplicate_of

`action` qiymatlari:
    kochir     — yangi joyga nusxalanadi
    arxiv      — 99_archive ga (zaxira, dublikat, eskirgan)
    import     — fani/turi noaniq → 09_import da tasdiq kutadi
    tegilmaydi — material emas (kod, brand, landing, tasks…)

NEGA ALOHIDA QADAM. 32 mingdan ortiq fayl va 5 GB material bor;
kodda 1000 dan ortiq qattiq yozilgan yo'l uchraydi. Bularni bir
yo'la ko'chirish — productionni buzishning eng qisqa yo'li.
Shuning uchun tartib: REJA → nusxa → tekshirish → havolani
almashtirish → sinov → arxiv. Bu skript birinchi qadam va uning
natijasi odam ko'radigan jadval.

    venv/Scripts/python.exe tools/fanlar/reja.py
    venv/Scripts/python.exe tools/fanlar/reja.py --excel
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot.services.kontent.fan_yollari import (  # noqa: E402
    ARXIV, IMPORT, KATEGORIYALAR, MOCK, NAZARIYA, PDF, QOLLANMA, RASMLAR,
    TAKSONOMIYA, TEST_BAZA, VIDEO)

ILDIZ = Path(__file__).resolve().parents[2]

KENGAYTMA = {
    ".pdf", ".docx", ".doc", ".xlsx", ".xls", ".csv", ".json", ".txt",
    ".md", ".png", ".jpg", ".jpeg", ".webp", ".tex", ".rar", ".zip",
}

# Kod, muhit, kesh va ish papkalari — material emas.
OTKAZ_PAPKA = {
    ".git", "venv", "node_modules", "__pycache__", ".pytest_cache",
    ".claude", "logs", ".idea", ".vscode",
}

# Butunlay chetlab o'tiladigan ildizlar: ular material saqlamaydi.
# `tasks/` — ish hujjatlari, `docs/` — loyiha hujjatlari,
# `scratchpad*` — vaqtinchalik, `landing`/`brand` — sayt.
TEGILMAYDIGAN_ILDIZ = {
    "tasks", "docs", "landing", "brand", "spec", "product-docs",
    "bot", "webapp", "tools", "scripts", "migrations", "tests",
    "arxiv", "Botmolumoti", "jadvallar", "kontent", "xato",
}

# Zaxira/eskirgan belgisi — nomda uchrasa arxivga.
ZAXIRA_BELGILARI = ("zaxira", ".bak", "predelete", "golden", "_old",
                    "eskirgan", "backup", "(2)", "(3)", "copy")

# ─────────────────────── qoidalar ───────────────────────
#
# Tartib MUHIM: birinchi mos kelgan qoida yutadi. Aniqrog'i
# yuqorida turadi, umumiysi pastda.
#
# (yo'l boshlanishi, fan, kategoriya)
QOIDALAR = [
    # ── fanlar/ — allaqachon fanga ajratilgan ──
    ("fanlar/matematika/nazariya", "matematika", NAZARIYA),
    ("fanlar/matematika/qollanma", "matematika", QOLLANMA),
    ("fanlar/matematika/yechimlar", "matematika", QOLLANMA),
    ("fanlar/matematika/testlar", "matematika", TEST_BAZA),
    ("fanlar/matematika/idc baza", "matematika", TEST_BAZA),
    ("fanlar/matematika/Idc", "matematika", TEST_BAZA),
    ("fanlar/matematika/mocktest", "matematika", MOCK),
    ("fanlar/matematika/mundarija", "matematika", TAKSONOMIYA),
    ("fanlar/matematika/videolar", "matematika", VIDEO),
    ("fanlar/matematika/INDEKS.md", "matematika", TAKSONOMIYA),

    ("fanlar/fizika/PREMIUM_QOLLANMA", "fizika", QOLLANMA),
    ("fanlar/fizika/PREMIUM_INNOVA", "fizika", QOLLANMA),
    ("fanlar/fizika/INOVA", "fizika", PDF),
    ("fanlar/fizika/testlar", "fizika", TEST_BAZA),
    ("fanlar/fizika/yechimlar", "fizika", QOLLANMA),
    ("fanlar/fizika/videolar", "fizika", VIDEO),

    ("fanlar/tarix/PREMIUM_QOLLANMA", "tarix", QOLLANMA),
    ("fanlar/tarix/telegram", "tarix", PDF),
    ("fanlar/tarix/nazariya", "tarix", NAZARIYA),
    ("fanlar/tarix/testlar", "tarix", TEST_BAZA),
    ("fanlar/tarix/mocktest", "tarix", MOCK),
    ("fanlar/tarix/mundarija", "tarix", TAKSONOMIYA),
    ("fanlar/tarix/videolar", "tarix", VIDEO),
    ("fanlar/tarix/yechimlar", "tarix", QOLLANMA),
    ("fanlar/tarix/Namuna", "tarix", IMPORT),
    ("fanlar/tarix/INDEKS.md", "tarix", TAKSONOMIYA),
    ("fanlar/biologiya", "biologiya", None),   # allaqachon standart
    ("fanlar/ona_tili", "ona_tili", None),

    # ── oquv_materiallari/ — tayyorlangan o'quv qo'llanmalari ──
    ("oquv_materiallari/_zaxira", None, ARXIV),
    ("oquv_materiallari/matematika", "matematika", QOLLANMA),
    ("oquv_materiallari/fizika", "fizika", QOLLANMA),
    ("oquv_materiallari/tarix", "tarix", QOLLANMA),

    # ── mavzularboyicha/ — xom manba (PDF darslik, taksonomiya Excel) ──
    ("mavzularboyicha/matematika", "matematika", None),
    ("mavzularboyicha/fizika", "fizika", None),
    ("mavzularboyicha/tarix", "tarix", None),
    ("mavzularboyicha/biologiya", "biologiya", None),

    # ── materials/ — matematika qoidalari va chizmalari ──
    ("materials/qoidalar", "matematika", NAZARIYA),
    ("materials/tikz", "matematika", NAZARIYA),
    ("materials/yechimlar", "matematika", QOLLANMA),
    ("materials/qoshimcha", "matematika", QOLLANMA),
    ("materials", "matematika", QOLLANMA),

    ("qollanmalar", "matematika", QOLLANMA),
    ("telegram_qollanma/matematika", "matematika", QOLLANMA),
    ("telegram_qollanma", "matematika", QOLLANMA),
    ("telegram_uchun/idc-geometriya", "matematika", QOLLANMA),
    ("telegram_uchun", "matematika", QOLLANMA),
    ("telegram_pdf", None, PDF),
    ("fizika_mavzular", "fizika", TAKSONOMIYA),
    ("mocktestlar/fizika", "fizika", MOCK),
    ("mocktestlar/matematika", "matematika", MOCK),
    ("mocktestlar/tarix", "tarix", MOCK),
    ("mocktestlar", None, MOCK),
    ("tarix_namuna", "tarix", IMPORT),
    ("tarix_tms_6sinf", "tarix", IMPORT),

    # ── data/ — bot ishlatadigan hosila fayllar ──
    #
    # DIQQAT: `idc_images` va `mock_rasm` bazadagi `image_path` bilan
    # bog'langan. Ular ko'chirilsa BAZA ham yangilanishi shart —
    # shuning uchun alohida `baza_bogliq` bayrog'i qo'yiladi.
    ("data/idc_images", "matematika", RASMLAR),
    ("data/mock_rasm", None, RASMLAR),
    ("data/nazariya_tex", None, NAZARIYA),
    ("data/tarix_darslik_matn", "tarix", NAZARIYA),
    ("data/cache", None, None),          # kesh — tegilmaydi
    ("data/fanlar", None, None),         # yangi joy — o'zi
]

# Bazadagi `image_path` va shunga o'xshash qiymatlar bilan bog'liq
# ildizlar. Ular ko'chirilsa baza ham yangilanishi shart.
BAZA_BOGLIQ = ("data/idc_images", "data/mock_rasm", "data/nazariya_tex")


def _fan_nomdan(yol: str) -> str | None:
    past = yol.lower()
    for fan, belgilar in (
        ("matematika", ("matemat", "math", "algebra", "geometr", "idc", "trig")),
        ("fizika", ("fizik", "physic", "mexanika", "optika", "elektr", "molekul")),
        ("tarix", ("tarix", "histor")),
        ("biologiya", ("biolog", "botanika", "zoolog", "anatom")),
        ("ona_tili", ("ona_tili", "onatili", "ona tili")),
    ):
        if any(b in past for b in belgilar):
            return fan
    return None


def _kategoriya_nomdan(yol: str, kengaytma: str) -> str:
    past = yol.lower()
    if any(b in past for b in ZAXIRA_BELGILARI):
        return ARXIV
    if "mock" in past:
        return MOCK
    if any(k in past for k in ("misol turlari", "misol_tur", "mavzular",
                               "taksonom", "spets", "mundarija", "indeks")):
        return TAKSONOMIYA
    if any(k in past for k in ("nazariya", "formula", "qoida", "ma'lumotnoma")):
        return NAZARIYA
    if any(k in past for k in ("qollanma", "qo'llanma", "konspekt", "premium")):
        return QOLLANMA
    if any(k in past for k in ("video", "youtube")):
        return VIDEO
    if kengaytma == ".pdf":
        return PDF
    if kengaytma in (".xlsx", ".xls", ".csv"):
        return TEST_BAZA
    if kengaytma in (".png", ".jpg", ".jpeg", ".webp"):
        return RASMLAR
    return IMPORT


def qaror(nisbiy: str, kengaytma: str) -> tuple[str | None, str, str]:
    """(fan, kategoriya, action) — bitta fayl uchun."""
    ildiz = nisbiy.split("/")[0]
    if ildiz in TEGILMAYDIGAN_ILDIZ or ildiz.startswith("scratchpad"):
        return None, "", "tegilmaydi"

    fan = kategoriya = None
    for boshlanish, q_fan, q_kat in QOIDALAR:
        if nisbiy == boshlanish or nisbiy.startswith(boshlanish + "/"):
            fan, kategoriya = q_fan, q_kat
            break
    else:
        # Qoida yo'q — nom bo'yicha taxmin
        fan = _fan_nomdan(nisbiy)

    if kategoriya is None:
        kategoriya = _kategoriya_nomdan(nisbiy, kengaytma)
    if fan is None:
        fan = _fan_nomdan(nisbiy)

    # Zaxira/dublikat belgisi qoidadan ham kuchli: `.golden.xlsx`
    # kanonik papkaga tushmasin.
    if any(b in nisbiy.lower() for b in ZAXIRA_BELGILARI):
        kategoriya = ARXIV

    if fan is None:
        return None, IMPORT, "import"
    if kategoriya == ARXIV:
        return fan, ARXIV, "arxiv"
    return fan, kategoriya, "kochir"


def _xesh(yol: Path) -> str:
    h = hashlib.md5()
    with open(yol, "rb") as fh:
        for bolak in iter(lambda: fh.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


def yig(ildiz: Path) -> list[dict]:
    qatorlar = []
    for papka, ichkilar, nomlar in os.walk(ildiz):
        ichkilar[:] = [p for p in ichkilar if p not in OTKAZ_PAPKA]
        for nom in nomlar:
            kengaytma = os.path.splitext(nom)[1].lower()
            if kengaytma not in KENGAYTMA:
                continue
            tola = Path(papka) / nom
            nisbiy = os.path.relpath(tola, ildiz).replace("\\", "/")
            fan, kategoriya, action = qaror(nisbiy, kengaytma)
            if action == "tegilmaydi":
                continue
            try:
                hajm = tola.stat().st_size
            except OSError:
                continue

            nishon = (f"data/fanlar/{fan}/{kategoriya}/{Path(nisbiy).name}"
                      if fan else f"data/fanlar/?/{IMPORT}/{Path(nisbiy).name}")
            qatorlar.append({
                "current_path": nisbiy,
                "subject": fan or "unknown",
                "category": kategoriya,
                "ext": kengaytma,
                "size": hajm,
                "target_path": nishon,
                "action": action,
                "db_linked": any(nisbiy.startswith(b) for b in BAZA_BOGLIQ),
                "duplicate_of": "",
            })
    return qatorlar


def dublikat_belgila(qatorlar: list[dict]) -> int:
    """Bir xil mazmunli fayllarni topadi va keyingilarini arxivga qo'yadi.

    BIRINCHISI (yo'li alifbo bo'yicha oldin turgani) kanonik joyda
    qoladi, qolganlari `99_archive/duplicates/` ga. Hech narsa
    o'chirilmaydi — 16-bo'lim talabi.
    """
    hajm_bilan = defaultdict(list)
    for q in qatorlar:
        if q["size"] > 1024:
            hajm_bilan[(q["size"], q["ext"])].append(q)

    belgilandi = 0
    for guruh in hajm_bilan.values():
        if len(guruh) < 2:
            continue
        xesh = defaultdict(list)
        for q in guruh:
            try:
                xesh[_xesh(ILDIZ / q["current_path"])].append(q)
            except OSError:
                continue
        for bir_xil in xesh.values():
            if len(bir_xil) < 2:
                continue
            bir_xil.sort(key=lambda q: q["current_path"])
            asl = bir_xil[0]
            for q in bir_xil[1:]:
                q["action"] = "arxiv"
                q["category"] = ARXIV
                q["duplicate_of"] = asl["current_path"]
                q["target_path"] = (
                    f"data/fanlar/{q['subject']}/{ARXIV}/duplicates/"
                    f"{Path(q['current_path']).name}")
                belgilandi += 1
    return belgilandi


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--excel", action="store_true", help="xlsx ham yasaydi")
    p.add_argument("--chiqish", default=str(ILDIZ / "data" / "fanlar" / "_reja"))
    a = p.parse_args()

    print("Fayllar yig'ilmoqda…")
    qatorlar = yig(ILDIZ)
    print(f"  {len(qatorlar)} material fayl\n")

    print("Dublikatlar tekshirilmoqda (xesh)…")
    dub = dublikat_belgila(qatorlar)
    print(f"  {dub} ta dublikat arxivga belgilandi\n")

    chiqish = Path(a.chiqish)
    chiqish.mkdir(parents=True, exist_ok=True)
    (chiqish / "reja.json").write_text(
        json.dumps(qatorlar, ensure_ascii=False, indent=1), encoding="utf-8")

    # Xulosa
    amal = Counter(q["action"] for q in qatorlar)
    print("═══ AMAL KESIMI ═══")
    for nom, soni in amal.most_common():
        hajm = sum(q["size"] for q in qatorlar if q["action"] == nom)
        print(f"  {nom:12s} {soni:6d} fayl  {hajm / 1e6:9.1f} MB")

    print("\n═══ FAN × KATEGORIYA (ko'chiriladiganlar) ═══")
    kesim = defaultdict(Counter)
    for q in qatorlar:
        if q["action"] == "kochir":
            kesim[q["subject"]][q["category"]] += 1
    for fan in sorted(kesim):
        qismlar = "  ".join(f"{k}:{v}" for k, v in sorted(kesim[fan].items()))
        print(f"  {fan:12s} {qismlar}")

    baza = [q for q in qatorlar if q["db_linked"]]
    print(f"\n⚠️  BAZAGA BOG'LIQ: {len(baza)} fayl "
          f"({sum(q['size'] for q in baza) / 1e6:.0f} MB)")
    print("    Bular ko'chirilsa `image_path` qiymatlari ham yangilanishi shart.")

    if a.excel:
        _excel(qatorlar, chiqish / "kochirish_rejasi.xlsx")
        print(f"\nExcel: {chiqish / 'kochirish_rejasi.xlsx'}")
    print(f"JSON:  {chiqish / 'reja.json'}")
    return 0


def _excel(qatorlar: list[dict], nishon: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Reja"
    ustunlar = ["current_path", "subject", "category", "ext", "hajm_MB",
                "target_path", "action", "db_linked", "duplicate_of"]
    ws.append(ustunlar)
    for katak in ws[1]:
        katak.font = Font(bold=True)
        katak.fill = PatternFill("solid", fgColor="DDEBF7")
    for q in qatorlar:
        ws.append([q["current_path"], q["subject"], q["category"], q["ext"],
                   round(q["size"] / 1e6, 3), q["target_path"], q["action"],
                   "HA" if q["db_linked"] else "", q["duplicate_of"]])
    for i, k in enumerate((62, 12, 16, 7, 9, 62, 12, 10, 55), start=1):
        ws.column_dimensions[get_column_letter(i)].width = k
    ws.freeze_panes = "A2"

    ws2 = wb.create_sheet("Xulosa")
    ws2.append(["subject", "category", "action", "fayl", "hajm_MB"])
    for katak in ws2[1]:
        katak.font = Font(bold=True)
        katak.fill = PatternFill("solid", fgColor="DDEBF7")
    guruh = defaultdict(lambda: [0, 0])
    for q in qatorlar:
        kalit = (q["subject"], q["category"], q["action"])
        guruh[kalit][0] += 1
        guruh[kalit][1] += q["size"]
    for (fan, kat, act), (soni, hajm) in sorted(guruh.items()):
        ws2.append([fan, kat, act, soni, round(hajm / 1e6, 2)])
    for i, k in enumerate((14, 16, 12, 9, 11), start=1):
        ws2.column_dimensions[get_column_letter(i)].width = k
    ws2.freeze_panes = "A2"
    wb.save(nishon)


if __name__ == "__main__":
    sys.exit(main())
