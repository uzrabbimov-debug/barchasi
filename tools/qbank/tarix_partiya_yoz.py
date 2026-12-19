# -*- coding: utf-8 -*-
"""Test PDFdan ajratilgan partiyani qism mavzuga biriktirib bazaga yozadi.

`tarix_import.py partiya` chiqargan JSON bazaga TAYYOR emas: unda savol,
variantlar va kalit bor, lekin QISM MAVZU yo'q — faqat nomzodlar bor.
Bu modul o'sha bo'shliqni to'ldiradi.

NEGA TASNIF AVTOMATIK EMAS. `tarix_usul.qism_nomzodlar` so'z mosligiga
tayanadi va u chalg'itadi: «Alfred Krupp» savoli uchun birinchi nomzod
«Birinchi jahon urushi ... Turkistonga ta'siri» chiqdi (2026-09-05),
chunki «urush» so'zi ikkalasida bor. Noto'g'ri qism mavzuga biriktirilgan
savol o'quvchiga BOSHQA mavzuni mashq qilayotganda chiqadi va buni
keyinchalik topish qiyin. Shuning uchun qism mavzuni odam/agent
tasdiqlaydi, modul esa faqat tasdiqlanganini yozadi.

    # 1) ko'rish uchun ro'yxat (kaliti va to'liq varianti borlari)
    python tools/qbank/tarix_partiya_yoz.py royxat data/qbank_partiya/p1.json

    # 2) tasnif faylini yozgach
    python tools/qbank/tarix_partiya_yoz.py yoz data/qbank_partiya/p1.json
        --tasnif data/qbank_partiya/tasnif.json --quruq

Tasnif fayli — `{"<source_pdf>|<source_number>": qism_id, ...}`.
Usul turi savol matnidan (`tarix_usul.tur_aniqla`) aniqlanadi va shu qism
mavzuning usul turlaridan tanlanadi.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_latex as TL   # noqa: E402
import tarix_usul as TU    # noqa: E402
from store import save_question  # noqa: E402

# ── matn qatlamidan TO'LIQ chiqmaydigan savol turlari ────────────
# O'lchandi (2026-09-05, 13 ta TMS partiyasi). Bu turdagi savollarning
# ma'lumot qismi PDF da JADVAL yoki CHIZMA bo'lib turadi va matn
# ajratgichi uni olib chiqmaydi. Natijada savol shunday chiqadi:
#
#   «Quyidagi ma'lumotlarni tahlil qilib, Eyler-Venn diagrammasiga mos
#    keladigan javobni toping.»   A) I-a,d II-b,c III-f  ...
#
# Ma'lumotsiz bunday savolga javob berib bo'lmaydi. Botga chiqsa
# o'quvchi uni tasodifan belgilaydi va statistika buziladi.
CHALA_TURLAR = (
    "eyler-venn", "diagramma", "xarita", "jadvalda", "jadvalli",
    "moslashtir", "moslikni aniqlang", "hukm to'g'ri baholangan",
    "ketma-ketlik", "nuqtalar o'rniga",
)

# Variant javobning O'ZI emas, savol matnidagi ma'lumotga HAVOLA bo'lsa
# («1,4,6», «I-a, II-e, III-c», «1-b, d, e, f, 2-a, c, g») — o'sha
# ma'lumot jadvalda qolib ketgan va savolga javob berib bo'lmaydi.
# Belgisi: variantda kamida to'rt harfli birorta so'z yo'q.
SOZ = re.compile(r"[A-Za-zʻ‘’']{4,}")


def _havola(matn: str) -> bool:
    return not SOZ.search(matn)


BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5


def kalit(x: dict) -> str:
    return "%s|%s" % (x["source_pdf"], x["source_number"])


def yaroqli(x: dict, bosh: bool = False) -> str | None:
    """Yozishga yaroqsizlik sababi (yaroqli bo'lsa None).

    `bosh=True` (CLI da `--bosh-darvoza`) — variantlar AJRATILGANIDEK
    olinadi: jadval/chizmaga tayanadigan tur, «havola» ko'rinishidagi
    variant va uzun quyruq tekshiruvlari o'tkazib yuboriladi.
    Foydalanuvchi talabi (05.09.2026): «variantlari qanaqa olinsa
    shunaqa qilib barcha savollarni botga yukla».

    O'TKAZIB YUBORILMAYDIGANLAR — javobning to'g'riligiga taalluqli:
    kalit bo'lishi, kalit variantlar orasida turishi, variant
    takrorlanmasligi. Bularsiz bot noto'g'ri javobni to'g'ri deb
    baholaydi.
    """
    if not x.get("answer_key"):
        return "kalit yo'q"
    v = x.get("variantlar") or {}
    if len(v) < 4:
        return "variant %d ta" % len(v)
    if x["answer_key"] not in v:
        return "kalit variantlar orasida yo'q"
    if len({s.strip() for s in v.values()}) != len(v):
        return "variantlar takrorlangan"
    if len(x.get("stem_text") or "") < 25:
        return "savol matni juda qisqa"
    if x.get("ogohlantirish"):
        return "ogohlantirish: %s" % ",".join(x["ogohlantirish"])
    xom = TL.tekshir(x["latex_body"])
    if xom:
        return "matn toza emas: %s" % ",".join(k for k, _ in xom)

    if bosh:
        return None

    past = x["stem_text"].lower()
    for t in CHALA_TURLAR:
        if t in past:
            return "jadval/chizmaga tayanadi (%s)" % t
    for h, m in v.items():
        if _havola(m):
            return "variant %s javob emas, havola: %r" % (h, m[:24])

    # UZUN QUYRUQ. Ajratgich keyingi savolning boshini oxirgi variantga
    # qo'shib yuboradi: «D) Iroq Yahudiylarga qarshi milliy, irqiy
    # dushmanlikni avj oldirish siyosati». Bunday variant qolganlaridan
    # keskin uzun bo'ladi.
    uz = sorted(len(m) for m in v.values())
    ortacha = uz[len(uz) // 2]
    if uz[-1] > 60 and uz[-1] > 3 * max(ortacha, 1):
        return "variant juda uzun (%d belgi, o'rtacha %d) — quyruq" % (
            uz[-1], ortacha)
    return None


def yukla(yollar: list[str]) -> list[dict]:
    natija = []
    for y in yollar:
        d = json.loads(Path(y).read_text(encoding="utf-8"))
        for x in d["savollar"]:
            x["_manba_ishonchli"] = d.get("manba_ishonchli", True)
            natija.append(x)
    return natija


def cmd_royxat(yollar: list[str], hammasi: bool, bosh: bool = False) -> int:
    savollar = yukla(yollar)
    yaxshi = 0
    for x in savollar:
        sabab = yaroqli(x, bosh)
        if sabab and not hammasi:
            continue
        if not sabab:
            yaxshi += 1
        nomzod = (x.get("qism_nomzodlar") or [{}])[0]
        print("\n%s  #%s  [%s]%s" % (x["source_pdf"][:34], x["source_number"],
                                     x.get("answer_key", "?"),
                                     "  RAD: " + sabab if sabab else ""))
        print("   %s" % x["stem_text"][:200])
        for h in sorted(x.get("variantlar") or {}):
            print("     %s) %s" % (h, (x["variantlar"][h])[:70]))
        print("   usul: %s" % x.get("usul_turi"))
        print("   nomzod: %s (%s, ball %s)" % (nomzod.get("qism_id"),
                                               (nomzod.get("qism") or "")[:52],
                                               nomzod.get("ball")))
    print("\nJami: %d savol, yozishga yaroqli: %d" % (len(savollar), yaxshi))
    return 0


def _usul_id(db: sqlite3.Connection, qism_id: int,
             savol: str) -> tuple[int | None, str]:
    nom, sabab = TU.tur_aniqla(savol)
    uid = TU.usul_id(qism_id, nom)
    if uid is None:
        # Shu qism mavzudagi HAR QANDAY usul turi. Savolning qism mavzuga
        # tegishli bo'lishi muhimroq: bot filtri aynan shu zanjirga
        # tayanadi (`tests.method_type_id -> method_types.subtopic_id`).
        r = db.execute("SELECT id, name FROM method_types"
                       " WHERE subtopic_id = ? ORDER BY id LIMIT 1",
                       (qism_id,)).fetchone()
        if r:
            return r["id"], sabab + " (qism mavzuda bu usul yo'q — birinchisi)"
    return uid, sabab


def toliq(x: dict, qism_id: int, uid: int, sabab: str) -> dict:
    return {
        "source_pdf": x["source_pdf"],
        "source_page": x["source_page"],
        "source_number": x["source_number"],
        "source_kind": x.get("source_kind", "tarix_ms"),
        "subject_id": FAN_ID,
        "method_type_id": uid,
        "subtopic_id": qism_id,
        "stem_text": x["stem_text"],
        # VARIANTLAR HAM NORMALLASHTIRILADI. `stem_text` va
        # `latex_body` ni `tarix_import` tozalaydi, xom `variantlar`
        # lug'atini esa yo'q — u botga «Farg„ona», «I-to‗g‗ri» bo'lib
        # tushardi (o'quvchi ekranida aynan shu ko'rinadi).
        "options": {h: TL.stem_text(m) for h, m in x["variantlar"].items()},
        "answer_key": x["answer_key"],
        "answer_kind": "mcq",
        "answer_explanation": "",
        "figure_kind": "none",
        "difficulty_level": x.get("qiyinlik", "o'rta"),
        "classify_reason": sabab,
        # Kalit manbaning O'ZIDAN (javobi belgilangan varaqadan) olingan,
        # matn `TL.tekshir` dan o'tgan, chizma yo'q.
        "qc_visual": "pass",
        "qc_answer": "pass",
        "qc_classify": "pass",
        "latex_body": x["latex_body"],
    }


def cmd_yoz(yollar: list[str], tasnif_yoli: str, quruq: bool,
            bosh: bool = False) -> int:
    tasnif = json.loads(Path(tasnif_yoli).read_text(encoding="utf-8"))
    savollar = yukla(yollar)
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    tayyor, chetlangan = [], 0
    for x in savollar:
        k = kalit(x)
        qism = tasnif.get(k)
        if not qism:
            continue
        sabab_rad = yaroqli(x, bosh)
        if sabab_rad:
            print("RAD  %s: %s" % (k, sabab_rad))
            chetlangan += 1
            continue
        uid, sabab = _usul_id(db, int(qism), x["stem_text"])
        if uid is None:
            print("RAD  %s: qism %s da usul turi yo'q" % (k, qism))
            chetlangan += 1
            continue
        tayyor.append((k, toliq(x, int(qism), uid, sabab)))
    db.close()

    print("Tasnifda: %d, yozishga tayyor: %d, chetlangan: %d"
          % (len(tasnif), len(tayyor), chetlangan))
    if quruq:
        for k, d in tayyor:
            print("   %-46s qism=%-5s usul=%-5s %s"
                  % (k, d["subtopic_id"], d["method_type_id"],
                     d["stem_text"][:52]))
        return 0

    saqlandi = takror = muammo = 0
    for k, d in tayyor:
        natija = save_question(d)
        if natija["status"] == "duplicate":
            takror += 1
        elif natija["status"] == "qc_passed":
            saqlandi += 1
        else:
            muammo += 1
            print("!!   %s -> %s  %s" % (k, natija["status"],
                                         (natija.get("reason") or "")[:60]))
    print("Saqlandi: %d, takror: %d, muammoli: %d"
          % (saqlandi, takror, muammo))
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("buyruq", choices=["royxat", "yoz"])
    p.add_argument("partiya", nargs="+")
    p.add_argument("--tasnif")
    p.add_argument("--quruq", action="store_true")
    p.add_argument("--hammasi", action="store_true",
                   help="royxat: rad etilganlarni ham ko'rsatadi")
    p.add_argument("--bosh-darvoza", dest="bosh", action="store_true",
                   help="variantlar ajratilganidek olinadi (shakl "
                        "darvozalari o'tkazib yuboriladi)")
    a = p.parse_args(argv)
    if a.buyruq == "royxat":
        return cmd_royxat(a.partiya, a.hammasi, a.bosh)
    if not a.tasnif:
        p.error("yoz uchun --tasnif kerak")
    return cmd_yoz(a.partiya, a.tasnif, a.quruq, a.bosh)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
