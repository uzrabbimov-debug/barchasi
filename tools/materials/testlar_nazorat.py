# -*- coding: utf-8 -*-
"""`fanlar/fizika/` nashrini to'liq nazoratdan o'tkazadi.

Har tekshiruv ilgari HAQIQATDA yuz bergan nuqsonni tutadi. Nashr
darvozadan o'tmasa, chiqish kodi 1 -- CI yoki qo'lda ishlatishga mos.

    python tools/materials/testlar_nazorat.py
    python tools/materials/testlar_nazorat.py --batafsil   # har nuqson
    python tools/materials/testlar_nazorat.py --tersin     # + qayta terish
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "migrations"))
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from bolimni_belgilash import BOLIMLAR  # noqa: E402
from yangibaza_import import matn_darvoza  # noqa: E402
from qism_mavzular import royxat, slug  # noqa: E402
# Rasm nomi va savol kaliti IKKI joyda hisoblanmasin -- nashr qanday
# yozgan bo'lsa, nazorat aynan shuni kutadi.
from testlarni_joylash import rasm_nomi, savol_kaliti  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
NASHR = ILDIZ / "fanlar" / "fizika" / "testlar"
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"
YECHIMLAR = ILDIZ / "fanlar" / "fizika" / "yechimlar"
MUTAXASSIS = ILDIZ / "fanlar" / "fizika" / "Mutaxasisuchun"
EXCEL_NOMI = "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx"

BOLIM_TARTIBI = {kalit: tartib for tartib, kalit, *_ in BOLIMLAR}

# Chizmalarda ruxsat etilgan uslub nomlari va TikZ kutubxonalari.
# Preambulada aniqlanmagan uslub «I do not know the key» beradi va
# chizma buzuq chiqadi -- kompilyatsiya esa davom etaveradi.
USLUBLAR = {"tzbelgi", "tzchiz", "tzurgch", "tzstrelka", "tzurgstr"}
RANGLAR = {"tzaso", "tzurg", "tzyash", "tzoch", "brand", "kul", "katakch",
           "black", "white", "gray", "red", "blue", "green", "orange"}
DEKORATSIYA = {"brace", "coil", "snake", "zigzag", "markings"}


class Nazorat:
    def __init__(self, batafsil: bool) -> None:
        self.batafsil = batafsil
        self.natija: list[tuple[str, int, list[str]]] = []

    def qayd(self, nom: str, nuqsonlar: list[str]) -> None:
        self.natija.append((nom, len(nuqsonlar), nuqsonlar))

    def chop(self) -> int:
        eni = max(len(n) for n, _, _ in self.natija) + 2
        print(f"\n{'NAZORAT':<{eni}}{'NUQSON':>8}  HOLAT")
        print("-" * (eni + 18))
        for nom, soni, misol in self.natija:
            print(f"{nom:<{eni}}{soni:>8}  "
                  f"{'o`tdi' if soni == 0 else 'YIQILDI'}")
            korsat = misol if self.batafsil else misol[:3]
            for x in korsat:
                print(f"      {x}")
            if not self.batafsil and soni > 3:
                print(f"      ... yana {soni - 3} ta")
        yiqilgan = sum(1 for _, s, _ in self.natija if s)
        print("-" * (eni + 18))
        print(f"{len(self.natija)} nazoratdan "
              f"{len(self.natija) - yiqilgan} ta o'tdi")
        return 1 if yiqilgan else 0


def baza_imzosi() -> str:
    h = hashlib.sha256()
    with BAZA.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()



def tikz_tekshir(shakl: str, kim: str) -> list[str]:
    """Chizmada noma'lum uslub yoki kutubxona ishlatilganmi.

    CHEGARASI: faqat `tz` bilan boshlanadigan nomlarni ko'radi --
    bizning uslublarimiz shunday nomlanadi. Butunlay boshqacha nomli
    uslub (`mening_uslubim`) bu tekshiruvdan o'tib ketadi; uni faqat
    kompilyator tutadi. Shuning uchun `--tersin` nazorati asosiy,
    bu esa arzon oldindan ogohlantirish.
    """
    yomon = []
    for u in set(re.findall(r"\btz\w+", shakl, re.I)):
        if u not in USLUBLAR | RANGLAR:
            yomon.append(f"{kim}: noma'lum uslub/rang `{u}`")
    for d in set(re.findall(r"decoration\s*=\s*\{?\s*([a-z]+)", shakl)):
        if d not in DEKORATSIYA:
            yomon.append(f"{kim}: noma'lum dekoratsiya `{d}`")
    if shakl.count(r"\begin{tikzpicture}") != shakl.count(r"\end{tikzpicture}"):
        yomon.append(f"{kim}: tikzpicture ochiq/yopiq soni teng emas")
    return yomon


def qism_yoli(q: dict) -> Path:
    return NASHR / f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}" / q["papka"]


def main() -> int:
    batafsil = "--batafsil" in sys.argv
    if not NASHR.exists():
        sys.exit("nashr topilmadi -- avval testlarni_joylash.py ni ishlating")
    n = Nazorat(batafsil)
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    imzo = baza_imzosi()
    qq = royxat()
    qq_id = {q["id"] for q in qq}

    # ── 1. Excel dagi har qism-mavzu papkasi bor va nashri yangi ──
    papka_xato, eskirgan = [], []
    for q in qq:
        j = qism_yoli(q) / "savollar.json"
        if not j.exists():
            papka_xato.append(f"{q['id']}: savollar.json yo'q")
            continue
        d = json.loads(j.read_text(encoding="utf-8"))
        if d.get("baza_imzosi") != imzo:
            eskirgan.append(f"{q['id']}: nashr eskirgan (imzo mos emas)")
    n.qayd(f"Excel dagi {len(qq)} qism-mavzu papkasi bor", papka_xato)
    n.qayd("nashr manba baza bilan bir xil", eskirgan)

    # ── 2. Har savolning qism-mavzusi bor va haqiqiy ─────────────
    ustunlar = {r[1] for r in db.execute("PRAGMA table_info(savollar)")}
    qm_xato = []
    if "qism_mavzu" not in ustunlar:
        qm_xato.append("`qism_mavzu` ustuni yo'q")
    else:
        for r in db.execute("SELECT bolim, manba_raqam, qism_mavzu "
                            "FROM savollar"):
            kim = f"{r['bolim']} {r['manba_raqam']}-savol"
            if not r["qism_mavzu"]:
                qm_xato.append(f"{kim}: qism-mavzusi yo'q")
            elif r["qism_mavzu"] not in qq_id:
                qm_xato.append(f"{kim}: `{r['qism_mavzu']}` Excel da yo'q")
    n.qayd("har savolning qism-mavzusi haqiqiy", qm_xato)

    # ── 3. Savol raqamlari to'liq {1..N}, dublikat yo'q ──────────
    tolamas, dublikat = [], []
    for _, kalit, _, _, _, kutilgan in BOLIMLAR:
        raqamlar = [r[0] for r in db.execute(
            "SELECT manba_raqam FROM savollar WHERE bolim = ?", (kalit,))]
        yoq = sorted(set(range(1, kutilgan + 1)) - set(raqamlar))
        if yoq:
            tolamas.append(f"{kalit}: yetishmaydi {yoq[:10]}")
        takror = {q for q in raqamlar if raqamlar.count(q) > 1}
        if takror:
            dublikat.append(f"{kalit}: takroriy raqam {sorted(takror)}")
    n.qayd("savol raqamlari to'liq", tolamas)
    n.qayd("dublikat savol yo'q", dublikat)

    # ── 4. Har savolning ichki butunligi ─────────────────────────
    bosh_matn, bosh_variant, yomon_javob, bosh_yechim = [], [], [], []
    chizmasiz, yozuv_nuqson, tikz_nuqson = [], [], []
    for r in db.execute("SELECT * FROM savollar ORDER BY bolim, manba_raqam"):
        kim = f"{savol_kaliti(r)} ({r['qism_mavzu']})"
        if not (r["matn"] or "").strip():
            bosh_matn.append(kim)
        bosh = [v for v in "abcd" if not (r[f"variant_{v}"] or "").strip()]
        if bosh:
            bosh_variant.append(f"{kim}: bo'sh variant {bosh}")
        # Javob bo'sh bo'lishi MUMKIN -- to'g'risi aniqlanmagan savol.
        # Lekin `tayyor` savolda albatta bo'lishi shart, aks holda
        # javobsiz savol testga chiqib ketadi.
        if r["javob"] is None:
            if r["holat"] == "tayyor":
                yomon_javob.append(f"{kim}: `tayyor`, lekin javobi yo'q")
        elif r["javob"] not in ("A", "B", "C", "D"):
            yomon_javob.append(f"{kim}: javob `{r['javob']}`")
        if r["holat"] == "tayyor" and not (r["yechim"] or "").strip():
            bosh_yechim.append(kim)
        if r["chizma_shart"] and not r["shakl"]:
            chizmasiz.append(kim)
        if r["holat"] == "tayyor":
            yomon = matn_darvoza(r["matn"], r["variant_a"], r["variant_b"],
                                 r["variant_c"], r["variant_d"], r["yechim"])
            if yomon:
                yozuv_nuqson.append(f"{kim}: {'; '.join(yomon)}")
        if r["shakl"]:
            tikz_nuqson += tikz_tekshir(r["shakl"], kim)
    n.qayd("savol matni bo'sh emas", bosh_matn)
    n.qayd("to'rtala variant to'la", bosh_variant)
    n.qayd("javob A--D oralig'ida", yomon_javob)
    n.qayd("tayyor savolda yechim bor", bosh_yechim)
    n.qayd("chizma shart bo'lsa -- bor", chizmasiz)
    n.qayd("yozuv standarti (13 sinf)", yozuv_nuqson)
    n.qayd("chizma ruxsat etilgan uslubda", tikz_nuqson)

    # ── 5. JSON va kalit nashri baza bilan mos ───────────────────
    mos_emas, kalit_xato, rasm_xato, chizma_xato = [], [], [], []
    nashrda: set[tuple[str, int]] = set()
    for q in qq:
        papka = qism_yoli(q)
        j = papka / "savollar.json"
        if not j.exists():
            continue
        nashr = {s["kalit"]: s for s in
                 json.loads(j.read_text(encoding="utf-8"))["savollar"]}
        nashrda |= set(nashr)
        k = {}
        kf = papka / "kalitlar.json"
        if kf.exists():
            k = json.loads(kf.read_text(encoding="utf-8"))["kalitlar"]
        else:
            kalit_xato.append(f"{q['id']}: kalitlar.json yo'q")

        for r in db.execute("SELECT * FROM savollar WHERE qism_mavzu = ?",
                            (q["id"],)):
            kalit_juft = savol_kaliti(r)
            kim = f"{q['id']} / {kalit_juft}"
            s = nashr.get(kalit_juft)
            if s is None:
                mos_emas.append(f"{kim}: nashrda yo'q")
                continue
            if s["matn"] != r["matn"] or s["javob"] != r["javob"]:
                mos_emas.append(f"{kim}: matn/javob farq qiladi")
            if r["holat"] == "tayyor":
                if k.get(savol_kaliti(r)) != r["javob"]:
                    kalit_xato.append(f"{kim}: kalit farq qiladi")
            nom = rasm_nomi(r)
            p = papka / "savol_rasmlari" / nom
            if not p.exists():
                rasm_xato.append(f"{kim}: savol rasmi yo'q")
            elif p.stat().st_size < 2000:
                rasm_xato.append(f"{kim}: rasm {p.stat().st_size} bayt "
                                 f"-- bo'sh chiqqan")
            if r["shakl"]:
                c = papka / "chizmalar" / nom
                if not c.exists():
                    chizma_xato.append(f"{kim}: chizma rasmi yo'q")
                elif c.stat().st_size < 1000:
                    chizma_xato.append(f"{kim}: chizma rasmi bo'sh")
    n.qayd("JSON nashri baza bilan mos", mos_emas)
    n.qayd("kalitlar nashri javob bilan mos", kalit_xato)
    n.qayd("har savolning rasmi bor", rasm_xato)
    n.qayd("har chizmaning rasmi bor", chizma_xato)

    # ── 6. Bitta savol bitta papkada (dublikat nashr) ────────────
    bazada = {savol_kaliti(r) for r in db.execute(
        "SELECT bolim, manba_id, manba_bet, manba_raqam FROM savollar")}
    yolgan = []
    if bazada - nashrda:
        yolgan.append(f"{len(bazada - nashrda)} savol nashrga tushmagan")
    ortiqcha = nashrda - bazada
    if ortiqcha:
        yolgan.append(f"{len(ortiqcha)} savol nashrda bor, bazada yo'q")
    n.qayd("nashr va baza savollari bir xil", yolgan)

    # ── 7. Ko'chmay qolgan rasm yo'q ─────────────────────────────
    jami_rasm = len(list(NASHR.rglob("*.png")))
    kutilgan = db.execute("SELECT COUNT(*), SUM(shakl IS NOT NULL) "
                          "FROM savollar").fetchone()
    kerak = kutilgan[0] + (kutilgan[1] or 0)
    rasm_soni = ([] if jami_rasm == kerak
                 else [f"nashrda {jami_rasm} rasm, kerak {kerak}"])
    n.qayd("rasmlar soni to'g'ri", rasm_soni)

    # ── 8. Mavzu qo'llanmalari joyida va to'liq ─────────────────
    # Qo'llanmalar DASTUR mavzulari bo'yicha yasaladi (kitob bo'limi
    # bo'yicha emas) -- shundagina boshqa manbalardan kelgan savollar
    # ham hujjatga tushadi. Bet soni savol soniga nomutanosib kam
    # bo'lsa hujjat yarim to'xtagan.
    mavzu_nomi = {}
    for q in qq:
        mavzu_nomi.setdefault(q["mavzu"], q["mavzu_nomi"])
    # Uch to'plam: o'quvchi uchun yechimsiz, o'qituvchi uchun ikkalasi.
    # `chegara` -- savol/bet nisbatining yuqori chegarasi: undan
    # oshsa hujjat yarim to'xtagan (ekranlanmagan `%` shunday qilgan).
    # `nazariya/` va `yechimlar/` -- MAVZU darajasida (22 ta hujjat).
    for papka, nom, qolip, chegara in (
            (NAZARIYA, "nazariya (yechimsiz)",
             "{n:02d}-{s}/{n:02d}-{s}-savollar.pdf", 16),
            (YECHIMLAR, "yechimlar (yechim bilan)",
             "{n:02d}-{s}-yechim.pdf", 8)):
        xato = []
        for mavzu, nomi in sorted(mavzu_nomi.items()):
            p = papka / qolip.format(n=mavzu, s=slug(nomi))
            if not p.exists():
                xato.append(f"{mavzu}-mavzu: PDF yo'q ({p.name})")
                continue
            info = subprocess.run(["pdfinfo", str(p)], capture_output=True,
                                  text=True).stdout
            m = re.search(r"^Pages:\s+(\d+)", info, re.M)
            bet = int(m.group(1)) if m else 0
            savol = db.execute(
                "SELECT COUNT(*) FROM savollar WHERE qism_mavzu LIKE ? "
                "AND holat = 'tayyor'", (f"{mavzu:02d}%",)).fetchone()[0]
            if bet == 0:
                xato.append(f"{mavzu}-mavzu: PDF bo'sh")
            elif savol / bet > chegara:
                xato.append(f"{mavzu}-mavzu: {savol} savol atigi {bet} betda "
                            f"-- hujjat yarim qolgan bo'lishi mumkin")
        n.qayd(f"PDF to'liq -- {nom}", xato)

    # `Mutaxasisuchun/` -- QISM-MAVZU darajasida (134 paket).
    # Yechimsiz hujjatda har savol bitta varaq, ya'ni bet soni savol
    # sonidan KAM bo'lmasligi kerak. Kam bo'lsa hujjat yarim qolgan.
    for tur, chegara in (("savollar", 1.0), ("yechim", 8.0)):
        xato = []
        for q in qq:
            savol = db.execute(
                "SELECT COUNT(*) FROM savollar WHERE qism_mavzu = ? "
                "AND holat = 'tayyor'", (q["id"],)).fetchone()[0]
            p = (MUTAXASSIS / f"{q['mavzu']:02d}-{slug(q['mavzu_nomi'])}"
                 / q["papka"] / f"{q['id']}-{slug(q['nom'])}-{tur}.pdf")
            if not savol:
                if p.exists():
                    xato.append(f"{q['id']}: savol yo'q, lekin PDF bor")
                continue
            if not p.exists():
                xato.append(f"{q['id']}: PDF yo'q ({p.name})")
                continue
            info = subprocess.run(["pdfinfo", str(p)], capture_output=True,
                                  text=True).stdout
            m = re.search(r"^Pages:\s+(\d+)", info, re.M)
            bet = int(m.group(1)) if m else 0
            if bet == 0:
                xato.append(f"{q['id']}: PDF bo'sh")
            elif savol / bet > chegara:
                xato.append(f"{q['id']}: {savol} savol atigi {bet} betda")
        n.qayd(f"Mutaxasisuchun -- {tur}", xato)

    # ── 9. Mavzular Excel nusxasi asl bilan bir xilmi ────────────
    excel_xato = []
    nusxa = ILDIZ / "fanlar" / "fizika" / "mavzular" / EXCEL_NOMI
    asl = ILDIZ / "mavzularboyicha" / "fizika" / EXCEL_NOMI
    if not nusxa.exists():
        excel_xato.append("nusxa yo'q: fanlar/fizika/mavzular/")
    elif not asl.exists():
        excel_xato.append("asl nusxa topilmadi: mavzularboyicha/fizika/")
    elif (hashlib.sha256(asl.read_bytes()).hexdigest()
          != hashlib.sha256(nusxa.read_bytes()).hexdigest()):
        excel_xato.append("nusxa asl fayldan farq qiladi -- eskirgan")
    n.qayd("mavzular Excel nusxasi yangi", excel_xato)

    # ── 10. Eng ishonchlisi: hujjatni QAYTA terib ko'rish ────────
    # Yuqoridagi qoidalar men BILGAN nuqsonlarni tutadi. Kompilyator
    # esa men bilmaganlarini ham topadi. Sekin (~3 daqiqa).
    if "--tersin" in sys.argv:
        tera_xato = []
        for _, kalit, sarlavha, *_ in BOLIMLAR:
            r = subprocess.run(
                [sys.executable, "tools/materials/yangibaza_hujjat.py",
                 "--bolim", kalit, "--sarlavha", sarlavha],
                cwd=ILDIZ, capture_output=True, text=True,
                encoding="utf-8", errors="replace")
            chiqish = (r.stdout or "") + (r.stderr or "")
            m = re.search(r"LaTeX xato: (\d+)", chiqish)
            if not m:
                tera_xato.append(f"{kalit}: terilmadi")
            elif int(m.group(1)):
                birinchi = re.search(r"LaTeX xato: \d+\n\s+(.+)", chiqish)
                tera_xato.append(
                    f"{kalit}: {m.group(1)} LaTeX xato"
                    + (f" -- {birinchi.group(1)[:60]}" if birinchi else ""))
        n.qayd("hujjat qayta terildi, LaTeX xatosi yo'q", tera_xato)

    return n.chop()


if __name__ == "__main__":
    raise SystemExit(main())
