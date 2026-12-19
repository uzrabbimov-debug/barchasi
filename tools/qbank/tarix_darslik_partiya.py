# -*- coding: utf-8 -*-
"""Darslikdan ajratilgan savollarni partiya-partiya ishlashga tayyorlaydi.

Ajratuvchi (`tarix_darslik.py`) OCHIQ savol beradi:
«Arxeologlar, antropologlar va etnograflar nimalarni o'rganadilar?»
Bot esa faqat MCQ ko'rsatadi (`bank_to_bot.py:267`). Demak har savolga
to'g'ri javob va uchta chalg'ituvchi kerak — va ular MANBA MATNIDAN
olinishi shart, o'ylab topilmasligi kerak.

Shuning uchun bu vosita har savol yoniga **darslik betining matnini**
qo'yadi. Javob ham, chalg'ituvchi ham shu matndan chiqadi va
`source_page_book` bilan tekshirib ko'rish mumkin.

TASHQI API ISHLATILMAYDI (`gates.scan_forbidden_imports` shuni
qo'riqlaydi). MCQ ga aylantirishni agent bet matnini O'QIB bajaradi.

    python tools/qbank/tarix_darslik_partiya.py --holat
    python tools/qbank/tarix_darslik_partiya.py --kitob 6-sinf --bet 10
    python tools/qbank/tarix_darslik_partiya.py --keyingi 5
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gates as G  # noqa: E402
import tarix_darslik as TD  # noqa: E402
import tarix_darslik_qamrov as TQ  # noqa: E402
import tarix_darslik_sarlavha as TS  # noqa: E402
import tarix_usul as TU  # noqa: E402

XOM = ILDIZ / "data" / "tarix_darslik_xom.json"


def yukla() -> list[dict]:
    if not XOM.exists():
        raise SystemExit("avval ajratish: python tools/qbank/tarix_darslik_ajrat.py")
    return json.loads(XOM.read_text(encoding="utf-8"))


def ijodiymi(s: dict) -> bool:
    """`_gate_ijodiy` bilan AYNI naqsh — ikki joyda ikki qoida bo'lmasin."""
    return bool(G.IJODIY_TOPSHIRIQ.search(s["matn"]))


def bet_matni(kitob: str, bet: int, oldin: int = 2) -> str:
    """Savol turgan bet + undan OLDINGI betlar matni.

    Faqat bitta bet YETMAYDI. O'lchandi (2026-08-26, 6-sinfning 6 beti,
    27 savol): savollarning 52 foizida javob shu bet matnida yo'q,
    chunki dars 1-3 bet oldin boshlangan va savol darsning OXIRIDA
    turadi. «Gilgamish haqida nimalarni bilasiz?» savoli 47-betda,
    «GILGAMISH HAQIDAGI RIVOYAT» darsi esa 46-betda.

    Dars boshi `tarix_darslik_sarlavha` bilan aniqlanadi; topilmasa
    `oldin` ta bet olinadi.
    """
    yol = TD.pdf_yoli(kitob)
    if not yol:
        return "(kitob topilmadi: %s)" % kitob
    d = fitz.open(yol)
    try:
        _, dars_boshi = TS.bet_sarlavhasi(d, bet)
    except Exception:                                   # noqa: BLE001
        dars_boshi = 0
    # Dars sarlavhasi shu betning O'ZIDA topilsa ham orqaga qaraladi:
    # darslik yoyilma (ikki bet) bo'yicha teriladi va bob oxiridagi
    # savollar yoyilmaning IKKALA betiga tegishli. «Gilgamish haqida
    # nimalarni bilasiz?» savoli 47-betda, javobi esa 46-betda.
    birinchi = min(dars_boshi or bet, bet - oldin)
    birinchi = max(1, birinchi)
    bolaklar = []
    for i in range(birinchi, bet + 1):
        if i < 1 or i > d.page_count:
            continue
        xom = d[i - 1].get_text("text", sort=True).replace("\n", " ")
        bolaklar.append("[%d-bet] %s" % (i, TD._tozala(xom)))
    d.close()
    return "\n\n".join(bolaklar)


def cmd_holat(savollar: list[dict]) -> None:
    import collections
    kitoblar = collections.Counter(s["kitob"] for s in savollar)
    ijodiy = sum(1 for s in savollar if ijodiymi(s))
    rasmli = sum(1 for s in savollar if s["rasmli"])
    print("Ajratilgan savol: %d" % len(savollar))
    print("  ijodiy (MCQ bo'lmaydi, karantin): %d (%.0f%%)"
          % (ijodiy, 100 * ijodiy / max(len(savollar), 1)))
    print("  rasmga tayanadi (bet kesiladi):   %d" % rasmli)
    print("  MCQ ga tayyor:                    %d" % (len(savollar) - ijodiy))
    print()
    for k, n in sorted(kitoblar.items()):
        ij = sum(1 for s in savollar if s["kitob"] == k and ijodiymi(s))
        print("  %-44s %4d  (ijodiy %d)" % (k[:42], n, ij))


def cmd_partiya(savollar: list[dict], kitob: str | None,
                bet: int | None, nechta: int) -> None:
    tanlangan = [s for s in savollar if not ijodiymi(s)]
    if kitob:
        tanlangan = [s for s in tanlangan if kitob.lower() in s["kitob"].lower()]
    if bet:
        tanlangan = [s for s in tanlangan if s["bet"] == bet]
    if not tanlangan:
        print("(mos savol yo'q)")
        return

    # Bet bo'yicha guruhlaymiz: bet matni bir marta o'qiladi va
    # shu betdagi HAMMA savol uchun kontekst bo'ladi.
    guruh: dict[tuple[str, int], list[dict]] = {}
    for s in tanlangan:
        guruh.setdefault((s["kitob"], s["bet"]), []).append(s)

    # Kitobga mos qism mavzular BIR MARTA chiqariladi. So'z mosligi
    # biriktirish uchun yaramaydi (o'lchandi: 68 % savolda 0-1 so'z),
    # kitobning davri esa ishonchli — 6-sinf «Qadimgi dunyo» savoli
    # 1917-yil inqilobiga tegishli bo'la olmaydi.
    kitoblar = sorted({k for k, _ in guruh})
    for kn in kitoblar:
        qismlar = TQ.nomzod_qismlar(kn)
        if not qismlar:
            print("!! %s uchun mavzu doirasi belgilanmagan "
                  "(tarix_darslik_qamrov.KITOB_MAVZULARI)" % kn[:44])
            continue
        print("#" * 72)
        print("# %s  ->  %d ta nomzod qism mavzu" % (kn[:52], len(qismlar)))
        oxirgi = None
        for q in qismlar:
            if q["mavzu"] != oxirgi:
                oxirgi = q["mavzu"]
                print("#   [%s] %s" % (q["bolim"][:18], q["mavzu"][:52]))
            print("#       %-6d %s" % (q["qism_id"], q["qism"][:60]))
        print("#" * 72)
        print()

    for i, ((k, b), ss) in enumerate(sorted(guruh.items())):
        if i >= nechta:
            break
        sarlavha = ss[0].get("sarlavha", "")
        print("=" * 72)
        print("KITOB: %s   BET: %d   savol: %d" % (k, b, len(ss)))
        print("DARS: %s" % (sarlavha or "(sarlavha topilmadi)"))
        print("-" * 72)
        print("MANBA MATNI (javob va chalg'ituvchilar SHU YERDAN olinadi):")
        print(bet_matni(k, b)[:5200])
        print("-" * 72)
        for s in sorted(ss, key=lambda x: x["nom"]):
            print("  %d. %s" % (s["nom"], s["matn"]))
            if s["rasmli"]:
                print("     [RASMGA TAYANADI -> figure_kind='cropped']")
            tur, sabab = TU.tur_aniqla(s["matn"])
            print("     usul turi: %s  (%s)" % (tur, sabab[:50]))
        print()


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--holat", action="store_true")
    p.add_argument("--kitob")
    p.add_argument("--bet", type=int)
    p.add_argument("--keyingi", type=int, default=1,
                   help="nechta BET ko'rsatilsin")
    a = p.parse_args(argv)

    savollar = yukla()
    if a.holat:
        cmd_holat(savollar)
        return 0
    cmd_partiya(savollar, a.kitob, a.bet, a.keyingi)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
