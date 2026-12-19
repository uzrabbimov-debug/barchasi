# -*- coding: utf-8 -*-
"""«Har bir mavzu bo'yicha 20 tadan test» docx -> mavzu bo'yicha partiya.

Nega alohida o'quvchi. Umumiy ajratuvchi (`tarix_import`) bu fayldan 918
savolni to'liq oldi, lekin KALITNI umuman topmadi: kalit har mavzuning
oxirida bitta qatorda turadi (`JAVOB KALITI: 1-C  2-D ...`), alohida
faylda emas. Fayl tuzilishi esa juda qat'iy — mavzu sarlavhasi, «Qamrov:»
qatori, 20 ta savol, kalit qatori — shuning uchun uni taxmin qilmasdan,
to'g'ridan-to'g'ri o'qish mumkin.

Eng muhimi: savollar MAVZUGA ALLAQACHON bo'lingan. Tarixdagi asosiy
muammo — testni to'g'ri darsga bog'lash (matn o'xshashligi bilan
o'lchanganda 54% aniqlik) — bu faylda umuman yo'q: sarlavha darsning
o'z nomi.

IKKI KO'RINISH. 6-sinf faylida savol va to'rt variant BITTA paragrafda,
«Qamrov:» ham paragraf, kalit esa `JAVOB KALITI: 1-C ...` qatori. 7-sinf
fayllarida esa savol va har bir variant ALOHIDA paragraf, «Qamrov:»
JADVAL katagida, kalit «Javob kaliti» sarlavhasidan keyingi `1-A | 2-B`
qatori. Shuning uchun hujjat paragraf va jadvallar bilan birga, TARTIBI
saqlangan holda o'qiladi va savol variantlari paragraflar bo'ylab yig'iladi.

    python tools/qbank/tarix_har_mavzu_20.py                    # hisobot
    python tools/qbank/tarix_har_mavzu_20.py --fayl <docx>
    python tools/qbank/tarix_har_mavzu_20.py --chiqish <papka>
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAYL = (ILDIZ / "mavzularboyicha" / "tarix" / "Milliy sertifikat testlari"
        / "6_sinf_qadimgi_dunyo_tarixi_har_mavzu_20_test.docx")

SARLAVHA = re.compile(r"^(\d{1,2})\.\s+(\S.*)$")
# «3. 2-3-mavzular. Franklar davlati» — sarlavhadagi darslik § havolasi
# nomga kirmaydi, baza nomi bilan solishtirishga xalaqit beradi.
MAVZU_OLDI = re.compile(r"^\d{1,2}(\s*[-–—]\s*\d{1,2})?\s*-?\s*mavzu(lar)?\.?\s*",
                        re.I)
SAVOL = re.compile(r"^(\d{1,3})\.\s+(.*)$", re.S)
VARIANT = re.compile(r"^([A-D])\)\s*(.+)$")
KALIT_QATOR = re.compile(r"^JAVOB KALITI\s*:\s*(.+)$", re.I)
# 7-sinf faylida kalit alohida qatorda: `1-A | 2-B | 3-C | ...`
KALIT_YOLGIZ = re.compile(r"^\d{1,3}\s*[-–—]\s*[A-D]"
                          r"([\s|,;]+\d{1,3}\s*[-–—]\s*[A-D])+$")
KALIT_JUFT = re.compile(r"(\d{1,3})\s*[-–—]\s*([A-D])")


def _elementlar(fayl: Path) -> list[str]:
    """Hujjat TARTIBIDA paragraf va jadval matnlari.

    «Qamrov:» 7-sinf fayllarida jadval katagida turadi; paragraflarni
    alohida o'qigan ajratuvchi uni ko'rmaydi va sarlavhani topa olmaydi.
    """
    import docx                                             # noqa: PLC0415
    from docx.table import Table                            # noqa: PLC0415
    from docx.text.paragraph import Paragraph               # noqa: PLC0415

    hujjat = docx.Document(str(fayl))
    natija: list[str] = []
    for bola in hujjat.element.body.iterchildren():
        if bola.tag.endswith("}p"):
            natija.append(Paragraph(bola, hujjat).text)
        elif bola.tag.endswith("}tbl"):
            natija.append("\n".join(
                k.text for q in Table(bola, hujjat).rows for k in q.cells))
    return natija


def _bloklar(elementlar: list[str]) -> list[dict]:
    """Mavzu bloklari: sarlavha + o'z elementlari."""
    bloklar: list[dict] = []
    for i, p in enumerate(elementlar):
        m = SARLAVHA.match(p.strip())
        # Sarlavhaning yagona ishonchli belgisi — ostidagi «Qamrov:».
        # Busiz «1. Kirish» va savolning «1. …» ini ajratib bo'lmaydi.
        if not m or "\n" in p:
            continue
        keyingi = elementlar[i + 1].strip() if i + 1 < len(elementlar) else ""
        if not keyingi.lower().startswith("qamrov"):
            continue
        bloklar.append({"tartib": int(m.group(1)),
                        "nom": MAVZU_OLDI.sub("", m.group(2).strip()),
                        "qamrov": keyingi.split(":", 1)[-1].strip(),
                        "boshi": i + 2})
    for j, b in enumerate(bloklar):
        b["oxiri"] = bloklar[j + 1]["boshi"] - 2 if j + 1 < len(bloklar)             else len(elementlar)
    return bloklar


def _savollar(qism: list[str]) -> tuple[list[dict], dict[int, str]]:
    kalitlar: dict[int, str] = {}
    savollar: list[dict] = []
    joriy: dict | None = None
    for p in qism:
        for qator in (q.strip() for q in p.split("\n")):
            if not qator:
                continue
            k = KALIT_QATOR.match(qator)
            if k or KALIT_YOLGIZ.match(qator):
                kalitlar.update({int(a): b.upper() for a, b
                                 in KALIT_JUFT.findall(k.group(1) if k else qator)})
                continue
            # Variantlar bitta qatorda ham kelishi mumkin:
            # `A) “Avesto”   B) eneolit   C) paleolit   D) sopol idish`
            bolaklar = re.split(r"\s{2,}(?=[A-D]\))", qator)
            topildi = False
            for bolak in bolaklar:
                v = VARIANT.match(bolak.strip())
                if v and joriy is not None:
                    joriy["variantlar"][v.group(1)] = v.group(2).strip()
                    topildi = True
            if topildi:
                continue
            m = SAVOL.match(qator)
            if m:
                joriy = {"raqam": int(m.group(1)), "matn": m.group(2).strip(),
                         "variantlar": {}}
                savollar.append(joriy)
    return [s for s in savollar if s["variantlar"]], kalitlar


def oqi(fayl: Path = FAYL) -> list[dict]:
    elementlar = _elementlar(fayl)
    natija = []
    for b in _bloklar(elementlar):
        savollar, kalitlar = _savollar(elementlar[b["boshi"]:b["oxiri"]])
        for s in savollar:
            s["answer_key"] = kalitlar.get(s["raqam"], "")
            # Kalit variant harfiga MOS kelishi shart. Mos kelmasa —
            # kalit qatori savollar bilan siljigan; bunday savolga
            # javob yozish yolg'on javob berish demakdir.
            if s["answer_key"] not in s["variantlar"]:
                s["answer_key"] = ""
            s["toliq"] = len(s["variantlar"]) >= 4
            s["stem_text"] = s["matn"]
        natija.append({**b, "savollar": savollar, "kalitlar_soni": len(kalitlar)})
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fayl")
    p.add_argument("--chiqish")
    a = p.parse_args()
    bloklar = oqi(Path(a.fayl) if a.fayl else FAYL)
    jami = kalitli = 0
    for b in bloklar:
        k = len([s for s in b["savollar"] if s["answer_key"] and s["toliq"]])
        jami += len(b["savollar"])
        kalitli += k
        belgi = "" if k == 20 else "   <-- %d" % k
        print("%2d. %-52s %2d savol, %2d kalit%s"
              % (b["tartib"], b["nom"][:52], len(b["savollar"]), k, belgi))
    print("\nJami %d mavzu, %d savol, %d kaliti bor" % (len(bloklar), jami, kalitli))
    if a.chiqish:
        papka = Path(a.chiqish)
        papka.mkdir(parents=True, exist_ok=True)
        for b in bloklar:
            (papka / ("mavzu-%02d.json" % b["tartib"])).write_text(
                json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Yozildi:", papka)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
