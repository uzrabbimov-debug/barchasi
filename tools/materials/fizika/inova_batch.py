"""Mavzularni 10 talik batch bilan ishlab chiqaradi.

Har batch: ko'chirish -> PDF -> QA -> manifest -> Coverage yangilash.
Batchda CRITICAL/HIGH xato chiqsa keyingi batch boshlanmaydi — muammo
qolgan 130 mavzuga tarqalib ketmasin.

Chiqish canonical: har mavzu alohida PDF, bo'lim papkasida. Bob yoki
kitob bundle keyinchalik alohida yig'iladi.

Ishlatish:
    python tools/materials/fizika/inova_batch.py 1 10      # 1-10 mavzu
    python tools/materials/fizika/inova_batch.py --holat   # umumiy holat
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import openpyxl

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_kochir as kochir  # noqa: E402
import inova_qa as qa  # noqa: E402
import inova_workbook as workbook  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
EXCEL = FIZIKA / "INOVA_mundarija.xlsx"
MANIFEST = FIZIKA / "workbook" / "manifest.json"
BATCH_HAJMI = 10

# QA bosqichlari va ularning og'irligi. CRITICAL bo'lsa batch to'xtaydi.
OGIRLIK = {
    "SOURCE": "CRITICAL",
    "QUESTION": "CRITICAL",
    "DIAGRAM": "HIGH",
    "WORKBOOK": "CRITICAL",
    # Formula xatosi savolning ma'nosini o'zgartiradi — batchni to'xtatadi.
    "FORMULA": "CRITICAL",
    "SOURCE_HIDING": "CRITICAL",
    # Mutaxassis ko'rigi talabi: xato emas, lekin publish bloklanadi.
    "FORMULA_REVIEW": "MEDIUM",
    "VISUAL": "HIGH",
    "BRAND": "MEDIUM",
}


def papka_nomi(matn: str) -> str:
    """Mavzu nomidan fayl tizimi uchun xavfsiz nom yasaydi."""
    almashuv = {"‘": "", "’": "", "'": "", "ʻ": "", "«": "", "»": ""}
    for eski, yangi in almashuv.items():
        matn = matn.replace(eski, yangi)
    matn = re.sub(r"[^\w\s-]", "", matn, flags=re.UNICODE)
    return re.sub(r"\s+", "-", matn.strip())[:60]


def mundarija() -> list[dict]:
    varaq = openpyxl.load_workbook(EXCEL, read_only=True)["Mundarija"]
    return [
        {"raqam": q[0], "bolim": q[1], "mavzu": q[2], "bet0": q[4], "bet1": q[5]}
        for q in varaq.iter_rows(min_row=2, values_only=True) if q[0] is not None
    ]


def manifestni_oq() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"mavzular": {}}


def mavzuni_ishla(qator: dict, bolim_papka: Path) -> dict:
    """Bitta mavzuni ko'chiradi, PDF yasaydi va QA dan o'tkazadi."""
    raqam = qator["raqam"]
    boshlangan = time.time()
    natija = {
        "raqam": raqam,
        "bolim": qator["bolim"],
        "mavzu": qator["mavzu"],
        "holat": "DRAFT",
    }

    asl = kochir.kochir(raqam)
    natija["savollar"] = asl["savollar_soni"]
    natija["chizmalar"] = sum(len(s.get("rasmlar", [])) for s in asl["savollar"])

    nazariya_bor = (FIZIKA / "nazariya" / f"{raqam:03d}.json").exists()
    natija["nazariya"] = "BOR" if nazariya_bor else "KUTILMOQDA"

    pdf = workbook.yasa(raqam)
    # Canonical joylashuv: bo'lim papkasi ichida, mavzu nomi bilan.
    nishon = bolim_papka / f"{raqam:03d}_{papka_nomi(qator['mavzu'])}.pdf"
    nishon.parent.mkdir(parents=True, exist_ok=True)
    nishon.write_bytes(pdf.read_bytes())
    natija["pdf"] = str(nishon.relative_to(ILDIZ)).replace("\\", "/")

    hisobot = qa.tekshir(raqam)
    natija["qa"] = {bosqich: len(xatolar) for bosqich, xatolar in hisobot.items()}
    natija["qa_xatolari"] = {b: x for b, x in hisobot.items() if x}
    natija["ogirlik"] = sorted(
        {OGIRLIK[b] for b, x in hisobot.items() if x},
        key=["CRITICAL", "HIGH", "MEDIUM"].index,
    )
    natija["holat"] = qa.publish_holati(raqam, hisobot).split(" ")[0]
    if natija["holat"] == "AUTO_QA_PASS" and not nazariya_bor:
        # Nazariya UZZEHN qo'shimchasi — usiz mavzu to'liq emas.
        natija["holat"] = "NAZARIYA_KUTILMOQDA"
    natija["soniya"] = round(time.time() - boshlangan, 1)
    return natija


def batch(birinchi: int, oxirgi: int) -> None:
    qatorlar = [q for q in mundarija() if birinchi <= q["raqam"] <= oxirgi]
    if not qatorlar:
        raise SystemExit(f"{birinchi}-{oxirgi} oralig'ida mavzu yo'q")

    manifest = manifestni_oq()
    natijalar = []
    toxtash = None

    for qator in qatorlar:
        bolim_papka = FIZIKA / "workbook" / papka_nomi(qator["bolim"])
        try:
            natija = mavzuni_ishla(qator, bolim_papka)
        except SystemExit as xato:
            natija = {"raqam": qator["raqam"], "mavzu": qator["mavzu"],
                      "holat": "XATO", "sabab": str(xato),
                      "ogirlik": ["CRITICAL"]}
        natijalar.append(natija)
        manifest["mavzular"][str(qator["raqam"])] = natija

        belgi = {"AUTO_QA_PASS": "OK", "PUBLISH_BLOCK": "BLOCK",
                 "NAZARIYA_KUTILMOQDA": "NAZ", "XATO": "XATO"}.get(
            natija["holat"], natija["holat"])
        print(f"  {qator['raqam']:3}. {qator['mavzu'][:44]:44} "
              f"{natija.get('savollar', 0):3} savol  "
              f"{natija.get('chizmalar', 0):3} chizma  [{belgi}]", flush=True)

        if "CRITICAL" in natija.get("ogirlik", []):
            toxtash = qator["raqam"]
            break

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1),
                        encoding="utf-8")

    print(f"\nBATCH {birinchi}-{oxirgi}")
    holatlar: dict[str, int] = {}
    for n in natijalar:
        holatlar[n["holat"]] = holatlar.get(n["holat"], 0) + 1
    for holat, soni in sorted(holatlar.items()):
        print(f"  {holat:22} {soni}")
    print(f"  Savol: {sum(n.get('savollar', 0) for n in natijalar)}, "
          f"chizma: {sum(n.get('chizmalar', 0) for n in natijalar)}")

    if toxtash:
        print(f"\nBATCH TO'XTATILDI — {toxtash}-mavzuda CRITICAL xato. "
              "Keyingi batch boshlanmaydi.")
        for bosqich, xatolar in natijalar[-1].get("qa_xatolari", {}).items():
            for xato in xatolar[:5]:
                print(f"    {bosqich}: {xato}")
        raise SystemExit(1)


def holat() -> None:
    manifest = manifestni_oq()["mavzular"]
    jami = len(mundarija())
    holatlar: dict[str, int] = {}
    for n in manifest.values():
        holatlar[n["holat"]] = holatlar.get(n["holat"], 0) + 1
    print(f"Ishlangan: {len(manifest)} / {jami}")
    for h, soni in sorted(holatlar.items()):
        print(f"  {h:22} {soni}")
    qolgan = jami - len(manifest)
    if qolgan:
        keyingi = min(
            q["raqam"] for q in mundarija() if str(q["raqam"]) not in manifest
        )
        print(f"Keyingi batch: {keyingi}-{keyingi + BATCH_HAJMI - 1}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--holat":
        holat()
    else:
        batch(int(sys.argv[1]), int(sys.argv[2]))
