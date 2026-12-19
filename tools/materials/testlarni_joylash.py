# -*- coding: utf-8 -*-
"""Toza fizika bazasini `fanlar/fizika/testlar/` ga Excel tartibida joylaydi.

Manba -- `data/fzikayangibaza/fizika.db` (DTM 2019 to'plami, har savol
mustaqil yechilib rasmiy kalit bilan solishtirilgan). Nusxa OLINMAYDI:
bazaning o'zi manba bo'lib qoladi, bu yerga faqat undan yasalgan nashr
chiqadi. Har nashrga manba bazaning SHA-256 imzosi yoziladi -- keyin
`testlar_nazorat.py` nashr eskirganini shundan biladi.

Tuzilma Excel (`Fizika_Milliy_Sertifikat_Mavzular`) bilan AYNAN bir xil:
22 mavzu, 134 qism-mavzu. Kitobning 16 bo'limi bilan aralashtirmang --
u manba, bu esa dastur tuzilmasi. Har savolning `bolim` va `raqam`
maydonida kitobdagi o'rni saqlanadi.

    testlar/
      INDEKS.md
      01-kinematika/
        INDEKS.md
        0101-mexanik-harakat-.../
          savollar.json      matn, variant, javob, yechim, chizma kodi
          kalitlar.json      faqat javoblar
          savol_rasmlari/    har savol bitta PNG
          chizmalar/         faqat chizma

Savoli yo'q qism-mavzu ham papka sifatida ochiladi -- bo'shliq
yashirilmasin, INDEKS.md da ko'rinib tursin.

    python tools/materials/testlarni_joylash.py --quruq
    python tools/materials/testlarni_joylash.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from bolimni_belgilash import BOLIMLAR  # noqa: E402
from qism_mavzular import royxat, slug  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
HUJJATLAR = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"
NASHR = ILDIZ / "fanlar" / "fizika" / "testlar"
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"

MAYDONLAR = ("manba_raqam", "matn", "variant_a", "variant_b", "variant_c",
             "variant_d", "javob", "yechim", "shakl", "daraja",
             "chizma_shart", "holat", "izoh", "bolim", "qism_mavzu")

# Kitob bo'limi -> nashrdagi tartib raqami (rasm nomini topish uchun)
BOLIM_TARTIBI = {kalit: tartib for tartib, kalit, *_ in BOLIMLAR}


def baza_imzosi() -> str:
    h = hashlib.sha256()
    with BAZA.open("rb") as f:
        for bolak in iter(lambda: f.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


def rasm_nomi(r: sqlite3.Row) -> str:
    """Rasm fayl nomi MANBADAGI o'ringa bog'langan, qism-mavzuga emas.

    Sabab: qism-mavzu tasnifi kelajakda o'zgarishi mumkin, manbadagi
    o'rin esa o'zgarmaydi -- rasm nomi barqaror bo'lishi kerak.

    DTM kitobi uchun `NN-bolim-RRR.png`, boshqa manbalar uchun
    `qBET-RRR.png`.

    `manba_id` ATAYLAB ishlatilmaydi: `bet` oralig'i manbani
    o'zi bildiradi (`manbalar.py`), shuning uchun manba yozuvi
    tuzatilsa ham rasm nomi o'zgarmaydi -- 1500 dan ortiq rasmni
    qayta yasash kerak bo'lmaydi.
    """
    if r["bolim"]:
        return (f"{BOLIM_TARTIBI[r['bolim']]:02d}-{r['bolim']}-"
                f"{r['manba_raqam']:03d}.png")
    return f"q{r['manba_bet']}-{r['manba_raqam']:03d}.png"


def savol_kaliti(r: sqlite3.Row) -> str:
    """Savolni manbadagi o'rni bo'yicha yagona ataydigan kalit.

    `kalitlar.json` shu kalitni ishlatadi. DTM kitobi uchun
    `bolim-raqam`, boshqa manbalar uchun `qBET-RAQAM`.
    `manba_id` ishlatilmaydi -- sabab `rasm_nomi` da yozilgan.
    """
    if r["bolim"]:
        return f"{r['bolim']}-{r['manba_raqam']}"
    return f"q{r['manba_bet']}-{r['manba_raqam']}"


def savol_dict(r: sqlite3.Row) -> dict:
    d = {k: r[k] for k in MAYDONLAR}
    d["raqam"] = d.pop("manba_raqam")
    d["yechim"] = [q for q in (d["yechim"] or "").split("\n") if q.strip()]
    d["chizma_shart"] = bool(d["chizma_shart"])
    # Yo'l fayl BORLIGIGA emas, savolning o'ziga qarab yoziladi --
    # manba baza yagona haqiqat. Rasm yasalmagan bo'lsa nazorat
    # («har savolning rasmi bor») buni tutadi; JSON esa quvur qaysi
    # tartibda yurgandan qat'i nazar bir xil chiqadi.
    # Savolni yagona ataydigan kalit. `(bolim, raqam)` yetarli EMAS:
    # DTM dan boshqa manbalarda `bolim` yo'q va turli to'plamdagi
    # 7-savollar bir-birini bosib ketadi.
    d["kalit"] = savol_kaliti(r)
    d["manba_bet"] = r["manba_bet"]
    nom = rasm_nomi(r)
    d["savol_rasmi"] = f"savol_rasmlari/{nom}"
    d["chizma_rasmi"] = f"chizmalar/{nom}" if d["shakl"] else None
    return d


def main() -> int:
    quruq = "--quruq" in sys.argv
    if not BAZA.exists():
        sys.exit("manba baza topilmadi")
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    ustunlar = {r[1] for r in db.execute("PRAGMA table_info(savollar)")}
    if "qism_mavzu" not in ustunlar:
        sys.exit("`qism_mavzu` ustuni yo'q -- avval "
                 "migrations/qism_mavzuni_belgilash.py ni ishlating")
    yozilmagan = db.execute("SELECT COUNT(*) FROM savollar "
                            "WHERE qism_mavzu IS NULL").fetchone()[0]
    if yozilmagan:
        sys.exit(f"{yozilmagan} savolning qism-mavzusi yo'q -- "
                 f"nashr yarim chiqmasligi uchun to'xtatildi")

    imzo = baza_imzosi()
    qq = royxat()
    # Tartib hujjat bilan BIR XIL bo'lishi shart: bot va PDF da
    # savollar boshqa ketma-ketlikda chiqsa o'quvchi adashadi.
    from manbalar import savol_tartibi
    manba_nom = {r["id"]: r["nom"] for r in db.execute("SELECT id, nom "
                                                       "FROM manbalar")}
    guruh: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for r in db.execute("SELECT * FROM savollar"):
        guruh[r["qism_mavzu"]].append(r)
    for k in guruh:
        guruh[k].sort(key=lambda r: savol_tartibi(
            manba_nom.get(r["manba_id"], ""), r["daraja"],
            r["manba_bet"] or 0, r["manba_raqam"] or 0))

    NASHR.mkdir(parents=True, exist_ok=True)
    mavzu_hisob: dict[int, dict] = defaultdict(
        lambda: {"savol": 0, "tayyor": 0, "chizma": 0, "qism": 0, "bosh": 0})
    print(f"{'QISM-MAVZU':<58}{'SAVOL':>6}{'CHIZMA':>8}")
    print("-" * 72)
    for q in qq:
        rows = guruh.get(q["id"], [])
        mavzu_papka = NASHR / f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}"
        papka = mavzu_papka / q["papka"]
        chizma = sum(1 for r in rows if r["shakl"])
        h = mavzu_hisob[q["mavzu"]]
        h["savol"] += len(rows)
        h["tayyor"] += sum(1 for r in rows if r["holat"] == "tayyor")
        h["chizma"] += chizma
        h["qism"] += 1
        h["bosh"] += 0 if rows else 1
        print(f"{'' if rows else '!'}{q['id']} {q['nom'][:52]:<52}"
              f"{len(rows):>6}{chizma:>8}")
        if quruq:
            continue

        papka.mkdir(parents=True, exist_ok=True)
        for tur in ("savol_rasmlari", "chizmalar"):
            (papka / tur).mkdir(exist_ok=True)
        # Savol boshqa qism-mavzuga ko'chsa, rasmi ESKI papkada qolib
        # ketadi. Hech qaysi nazorat uni «yo'q» demaydi -- fayl bor,
        # JSON da esa yo'q. Faqat «rasmlar soni» yiqiladi va sababi
        # ko'rinmaydi. Shu sababli nashrda yetim rasm o'chiriladi.
        kerakli = {rasm_nomi(r) for r in rows}
        for tur in ("savol_rasmlari", "chizmalar"):
            for png in (papka / tur).glob("*.png"):
                if png.name not in kerakli:
                    png.unlink()
        (papka / "savollar.json").write_text(
            json.dumps({"qism_mavzu": q["id"], "nom": q["nom"],
                        "mavzu": q["mavzu"], "mavzu_nomi": q["mavzu_nomi"],
                        "bolim": q["bolim"],
                        "manba": "DTM 2019 fizika to'plami",
                        "baza_imzosi": imzo,
                        "savollar": [savol_dict(r) for r in rows]},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        (papka / "kalitlar.json").write_text(
            json.dumps({"qism_mavzu": q["id"], "baza_imzosi": imzo,
                        "kalitlar": {
                            savol_kaliti(r): r["javob"]
                            for r in rows if r["holat"] == "tayyor"}},
                       ensure_ascii=False, indent=1), encoding="utf-8")
        (papka / "INDEKS.md").write_text(qism_indeksi(q, rows),
                                         encoding="utf-8")

    if not quruq:
        eskini_tozala()
        for mavzu in sorted(mavzu_hisob):
            qismlar = [q for q in qq if q["mavzu"] == mavzu]
            papka = NASHR / f"{mavzu:02d}-{slug(qismlar[0]['mavzu_nomi'])}"
            (papka / "INDEKS.md").write_text(
                mavzu_indeksi(qismlar, guruh, mavzu_hisob[mavzu]),
                encoding="utf-8")
        (NASHR / "INDEKS.md").write_text(
            bosh_indeks(qq, guruh, mavzu_hisob, imzo), encoding="utf-8")

    print("-" * 72)
    j = {k: sum(h[k] for h in mavzu_hisob.values())
         for k in ("savol", "tayyor", "chizma", "qism", "bosh")}
    print(f"{'JAMI':<58}{j['savol']:>6}{j['chizma']:>8}")
    print(f"\n{j['qism']} qism-mavzu, {j['bosh']} tasida savol yo'q")
    print(f"manba imzosi: {imzo[:16]}...")
    print("(quruq -- yozilmadi)" if quruq
          else f"nashr: {NASHR.relative_to(ILDIZ)}")
    return 0


def eskini_tozala() -> None:
    """Kitob bo'limi bo'yicha yasalgan eski tuzilma qoldig'ini olib tashlaydi.

    Rasmlar allaqachon qism-mavzu papkalariga ko'chirilgan.

    DIQQAT: papka nomi ikkala tuzilmada bir xil bo'lishi mumkin --
    `01-kinematika` kitobning 1-bo'limi ham, Excel ning 1-mavzusi ham.
    Bunday papkani butunlay o'chirib bo'lmaydi (ichida yangi qism-mavzu
    papkalari turibdi), shuning uchun faqat eski tuzilmaga xos fayllar
    nuqtama-nuqta olinadi: yangi tuzilmada mavzu darajasida
    `savol_rasmlari/`, `chizmalar/`, `savollar.json`, `kalitlar.json`
    BO'LMAYDI -- ular faqat qism-mavzu ichida bo'ladi.

    Ichida ko'chmagan rasm qolsa hech narsa o'chirilmaydi.
    """
    yangi = {f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}" for q in royxat()}
    for tartib, kalit, *_ in BOLIMLAR:
        eski = NASHR / f"{tartib:02d}-{kalit}"
        if not eski.exists():
            continue
        if eski.name in yangi:
            for nom in ("savol_rasmlari", "chizmalar"):
                p = eski / nom
                if not p.is_dir():
                    continue
                qolgan = list(p.glob("*.png"))
                if qolgan:
                    print(f"  DIQQAT: {eski.name}/{nom} da {len(qolgan)} "
                          f"rasm ko'chmadi -- saqlandi")
                    continue
                shutil.rmtree(p)
            for nom in ("savollar.json", "kalitlar.json"):
                (eski / nom).unlink(missing_ok=True)
            continue
        qolgan = [p for p in eski.rglob("*") if p.suffix.lower() == ".png"]
        if qolgan:
            print(f"  DIQQAT: {eski.name} da {len(qolgan)} rasm ko'chmadi "
                  f"-- papka saqlandi")
            continue
        shutil.rmtree(eski)


def qism_indeksi(q: dict, rows: list) -> str:
    if not rows:
        return f"""# {q['id']} — {q['nom']}

**{q['mavzu']}. {q['mavzu_nomi']}** · {q['bolim']}

> Bu qism-mavzuda hozircha savol **yo'q**. DTM 2019 to'plamida bu
> mavzuga oid masala uchramadi. Papka bo'shliq ko'rinib tursin deb
> ochilgan — savol qo'shilsa shu yerga tushadi.

Yasalgan: `tools/materials/testlarni_joylash.py`
"""
    manbalar = Counter(r["bolim"] for r in rows)
    tayyor = sum(1 for r in rows if r["holat"] == "tayyor")
    shubha = len(rows) - tayyor
    qatorlar = "\n".join(
        f"| {r['bolim']} {r['manba_raqam']} | {r['javob']} "
        f"| {'bor' if r['shakl'] else '—'} | {r['holat']} |" for r in rows)
    return f"""# {q['id']} — {q['nom']}

**{q['mavzu']}. {q['mavzu_nomi']}** · {q['bolim']}

| Nima | Soni |
|---|---|
| Savollar | {len(rows)} |
| Foydalanishga tayyor | {tayyor} |
| Ko'rik kutayotgan | {shubha} |
| Chizmasi bor | {sum(1 for r in rows if r['shakl'])} |

## Fayllar

| Fayl | Nima |
|---|---|
| `savollar.json` | matn, 4 variant, javob, qadamli yechim, TikZ chizma kodi, rasm yo'llari |
| `kalitlar.json` | faqat javoblar |
| `savol_rasmlari/` | har savol bitta PNG: raqam + matn + chizma + 4 variant |
| `chizmalar/` | faqat chizma (chizmasi bor savollarda) |

## Savollar

Manba: DTM 2019 to'plami — {', '.join(f'{k} ({v})' for k, v in manbalar.items())}

| Kitobdagi o'rni | Javob | Chizma | Holat |
|---|---|---|---|
{qatorlar}
"""


def mavzu_indeksi(qismlar: list[dict], guruh: dict, h: dict) -> str:
    q0 = qismlar[0]
    qatorlar = "\n".join(
        f"| {q['id']} | {q['nom']} | {len(guruh.get(q['id'], []))} "
        f"| [`{q['papka']}/`]({q['papka']}/) |" for q in qismlar)
    return f"""# {q0['mavzu']}. {q0['mavzu_nomi']}

**{q0['bolim']}**

| Nima | Soni |
|---|---|
| Qism-mavzular | {h['qism']} |
| Savollar | {h['savol']} |
| Foydalanishga tayyor | {h['tayyor']} |
| Chizmasi bor | {h['chizma']} |
| Savolsiz qism-mavzu | {h['bosh']} |

## Qism mavzular

| ID | Nomi | Savol | Papka |
|---|---|---|---|
{qatorlar}

Nazariyasi: `fanlar/fizika/nazariya/{q0['mavzu']:02d}-*/`
"""


def bosh_indeks(qq: list[dict], guruh: dict, mavzu_hisob: dict,
                imzo: str) -> str:
    satrlar, oldingi = [], None
    for q in qq:
        if q["mavzu"] == oldingi:
            continue
        oldingi = q["mavzu"]
        h = mavzu_hisob[q["mavzu"]]
        nomi = f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}"
        satrlar.append(f"| {q['mavzu']} | [{q['mavzu_nomi']}]({nomi}/) "
                       f"| {h['qism']} | {h['savol']} | {h['tayyor']} "
                       f"| {h['chizma']} | {h['bosh']} |")
    j = {k: sum(h[k] for h in mavzu_hisob.values())
         for k in ("savol", "tayyor", "chizma", "qism", "bosh")}
    return f"""# Fizika — testlar bazasi

> Yasalgan: `tools/materials/testlarni_joylash.py` ({date.today()}).
> Qo'lda tahrirlamang — tuzatish manba bazada qilinadi, keyin qayta yasaladi.

Tuzilma Milliy sertifikat dasturi bilan **aynan bir xil**:
{len(mavzu_hisob)} mavzu, {j['qism']} qism-mavzu
(manba: `fanlar/fizika/mavzular/Fizika_Milliy_Sertifikat_Mavzular…xlsx`).

Savollar DTM 2019 to'plamidan: har biri skanerdan ko'z bilan o'qilgan,
mustaqil yechilgan va rasmiy kalit bilan solishtirilgan. Chizmalar
TikZ da qaytadan chizilgan.

| # | Mavzu | Qism | Savol | Tayyor | Chizma | Bo'sh |
|---|---|---|---|---|---|---|
{chr(10).join(satrlar)}
| | **JAMI** | **{j['qism']}** | **{j['savol']}** | **{j['tayyor']}** | **{j['chizma']}** | **{j['bosh']}** |

## Papka tuzilmasi

```
testlar/NN-mavzu/NNNN-qism-mavzu/
  savollar.json      matn, 4 variant, javob, yechim, chizma kodi, rasm yo'llari
  kalitlar.json      faqat javoblar
  savol_rasmlari/    har savol bitta PNG: raqam + matn + chizma + 4 variant
  chizmalar/         faqat chizma
```

Rasm nomi **kitobdagi o'ringa** bog'langan (`01-kinematika-007.png`),
qism-mavzuga emas — tasnif kelajakda o'zgarsa ham nom barqaror qoladi.
Har savolning `bolim` va `raqam` maydonida kitobdagi o'rni saqlanadi.

## Holatlar

- **tayyor** — barcha nazoratdan o'tgan, mustaqil yechim rasmiy kalit
  bilan mos.
- **shubha** — mustaqil yechim kalit bilan kelishmadi; qaysi biri
  to'g'ri ekanini odam hal qilishi kerak. Ko'rik uchun:
  `fanlar/fizika/yechimlar/00-shubhali-korik.pdf`

Savolsiz qism-mavzular ({j['bosh']} ta) ham papka sifatida ochilgan —
bo'shliq yashirilmasin.

## Nazorat

```
python tools/materials/testlar_nazorat.py
```

Manba baza imzosi: `{imzo}`
"""


if __name__ == "__main__":
    raise SystemExit(main())
