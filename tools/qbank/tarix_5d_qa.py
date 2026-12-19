# -*- coding: utf-8 -*-
"""UZZEHN tarix 5 darajali bazasi (4775 test): brend matni + to'liq mashina QA.

    python tools/qbank/tarix_5d_qa.py

Manba: `fanlar/tarix/TEST/UZZEHN_Tarix_5_Darajali_25_Test_Har_Mavzu_6_11_sinf.xlsx`.
Chiqish: `data/tarix_5d/qa/` — items.json (brend matni + QA kodlari), summary.json, qa_report.csv.

BREND. O'quvchi ko'radigan matndan manba/darslik tilga olinishi olib tashlanadi («Quyidagi manba
ma’lumoti…» → «Quyidagi ma’lumot…»), apostroflar yagona ko'rinishga keltiriladi (o‘, g‘ — U+2018;
tutuq — U+2019), «‑» (U+2011) oddiy chiziqcha bo'ladi. Fakt, sana, ism o'zgarmaydi.

QA — namuna emas, HAR savol:
  FAIL    GLUED_WORDS (bo'shliqsiz yopishgan matn), KEY_MISMATCH (Kalit ≠ «To‘g‘ri javob»), OPTIONS_DUPLICATE, MATCH_TARGET_DUPLICATE,
          MAPPING_INVALID, OPTIONS_EQUIVALENT, KEY_WRONG / NO_CORRECT / MULTIPLE_CORRECT
          (mavzu fakt juftliklari bo'yicha hisoblangan to'g'ri javob kalit bilan mos emas),
          EXCERPT_NOT_IN_SOURCE
  REVIEW  UNVERIFIABLE_PAIR (juftlik mavzu faktlaridan tekshirib bo'lmadi), EXCERPT_PAGE_MISMATCH,
          ANSWER_IN_STEM, SOURCE_OR_BRAND_TEXT (tahrirdan keyin ham «darslik», @kanal va h.k. qolgan)
  WARN    ELIMINATION_GROUP (5 ta oddiy savol bir xil 4 variantdan foydalanadi — chiqarib tashlash bilan topiladi)
"""
from __future__ import annotations

import collections
import csv
import difflib
import json
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarix_uzzehn_yadro import bet_matnlari, skelet  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
EXCEL = ILDIZ / "fanlar/tarix/TEST/UZZEHN_Tarix_5_Darajali_25_Test_Har_Mavzu_6_11_sinf.xlsx"
CHIQ = ILDIZ / "data/tarix_5d/qa"
PDF = {"Qadimgi dunyo tarixi": "fanlar/tarix/telegram/06_sinf/06-sinf_Qadimgi_dunyo_tarixi_PREMIUM_QOLLANMA.pdf",
       "O‘zbekiston tarixi": "fanlar/tarix/telegram/{s:02d}_sinf/{s:02d}-sinf_Ozbekiston_tarixi_PREMIUM_QOLLANMA.pdf",
       "Jahon tarixi": "fanlar/tarix/telegram/{s:02d}_sinf/{s:02d}-sinf_Jahon_tarixi_PREMIUM_QOLLANMA.pdf"}
ODDIY_TESKARI = {"BEVOSITA_FAKT", "VOQEA→SANA"}                 # stem = ta'rif, javob = atama
ODDIY_TOGRI = {"ATAMA_MOSLASH", "FAKT_MOSLASH", "NOMDAN_MA’LUMOT", "TESKARI_MOSLIK", "NOM→MA’LUMOT"}  # «atama» → ta'rif

# ------------------------------------------------------------------ brend matni

MANBA_IBORALARI = [
    (r"Quyidagi manba ma’lumoti qaysi", "Quyidagi ma’lumot qaysi"),
    (r"^Manbaga ko‘ra\s+", ""),
    (r"\s+manbadagi ma’lumotga to‘liq mos\?", " to‘g‘ri tuzilgan?"),
    (r"\s+manbadagi ma’lumotga mos emas\?", " noto‘g‘ri tuzilgan?"),
    (r"^Manba faktlariga tayangan holda to‘g‘ri", "To‘g‘ri"),
    (r"\s+manbaga mos kelmaydigan", " noto‘g‘ri tuzilgan"),
    (r"\s+manba (ma’lumotlari|faktlari) bilan", ""),
    (r"\s+manba bilan", ""),
]
# «Yozma manbalar», «moddiy manba» — tarixiy atama, o'quvchiga ko'rinsa ham joiz. Faqat manbaga ishora qiluvchi iboralar.
QOLDIQ = re.compile(r"darslik|qo.llanma|karimov|@\w{3,}|\d+\s*[-‑]\s*bet|manba\s*:|manba(ga|dagi|ning)?\s+(ko.ra|ma.lumot|fakt)", re.I)
APOS = "'‘’ʻʼ`´‛′"


def brendla(s) -> str:
    if s is None:
        return ""
    s = str(s)
    for a in ("‐", "‑", "‒"):
        s = s.replace(a, "-")
    s = s.replace(" ", " ")
    # o‘ / g‘ — U+2018; boshqa harf ichidagi tutuq — U+2019 (bitta o'tishda, aks holda ‘ ham ’ ga aylanadi)
    s = re.sub(rf"(?<=\w)[{APOS}](?=\w)", lambda m: "‘" if s[m.start() - 1] in "oOgG" else "’", s)
    s = s.replace("“", "«").replace("”", "»").replace("„", "«")
    qatorlar = []
    for q in s.split("\n"):
        q = re.sub(r"[ \t]+", " ", q).strip()
        for a, b in MANBA_IBORALARI:
            q = re.sub(a, b, q)
        if q and q[0].islower() and not re.match(r"^[a-d]\)", q):
            q = q[0].upper() + q[1:]
        qatorlar.append(q)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(qatorlar)).strip()


# ------------------------------------------------------------------ o'qish

def mavzu_id(v) -> str:
    v = str(v).strip()
    m = re.match(r"^(\d+)([a-z]?)$", v)
    return f"{int(m.group(1)):03d}{m.group(2)}" if m else v


def oqi() -> tuple[list[dict], dict]:
    wb = openpyxl.load_workbook(EXCEL, read_only=True)
    yozuv = []
    for ws in wb.worksheets:
        if not ws.title.endswith("_sinf"):
            continue
        rows = list(ws.iter_rows(values_only=True))
        h = [str(x) for x in rows[0]]
        for r in rows[1:]:
            if r and r[0] is not None:
                yozuv.append(dict(zip(h, r)))
    mavzular = {}
    for r in list(wb["Mavzular"].iter_rows(values_only=True))[3:]:
        if r and r[0]:
            mavzular[(int(r[0]), mavzu_id(r[1]))] = {"nom": r[2], "bet": (int(r[3]), int(r[4]))}
    return yozuv, mavzular


# ------------------------------------------------------------------ fakt juftliklari

class Klaster:
    def __init__(self):
        self.ota = {}

    def top(self, x):
        self.ota.setdefault(x, x)
        while self.ota[x] != x:
            self.ota[x] = self.ota[self.ota[x]]
            x = self.ota[x]
        return x

    def qosh(self, a, b):
        self.ota[self.top(a)] = self.top(b)


def _oxshash(a: str, b: str, chegara: float) -> bool:
    if a == b:
        return True
    if min(len(a), len(b)) >= 4 and (a in b or b in a):
        return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= chegara


def juftlik(matn: str):
    if " — " not in matn:
        return None
    a, b = matn.split(" — ", 1)
    return a.strip(), b.strip()


class Faktlar:
    """Bir mavzudagi oddiy savollardan (atama ↔ ta'rif) juftliklar, sinonimlar klasterlanadi."""

    def __init__(self, qatorlar: list[dict]):
        self.juft = set()
        self.at, self.tr = Klaster(), Klaster()
        xom = []
        for x in qatorlar:
            javob = str(x["To‘g‘ri javob"])
            if x["Savol_turi"] in ODDIY_TESKARI and "?" in str(x["Savol"]):
                xom.append((javob, str(x["Savol"]).split("?", 1)[1]))
            elif x["Savol_turi"] in ODDIY_TOGRI:
                m = re.search(r"«([^»]+)»", str(x["Savol"]))
                if m:
                    xom.append((m.group(1), javob))
        # Sinonim atama faqat qavs orqali: «Tansoqchilar (xaros)» ≡ «Xaros» / «Tansoqchilar».
        # Oddiy qism-satr birlashtirilmaydi: «Budda» ≠ «Buddaviylik».
        for a, _ in xom:
            m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", a)
            if m:
                for qism in m.groups():
                    if len(skelet(qism)) >= 3:
                        self.at.qosh(skelet(a), skelet(qism))
        tariflar = sorted({skelet(t) for _, t in xom})
        for i, a in enumerate(tariflar):
            for b in tariflar[i + 1:]:
                if difflib.SequenceMatcher(None, a, b).ratio() >= 0.85:
                    self.tr.qosh(a, b)
        for a, t in xom:
            self.juft.add((self.at.top(skelet(a)), self.tr.top(skelet(t))))
        self.atama_bor = {a for a, _ in self.juft}
        self.tarif_bor = {t for _, t in self.juft}

    def _atama(self, a):
        s = self.at.top(skelet(a))
        return s if s in self.atama_bor else None

    def _tarif(self, t):
        s = skelet(t)
        if self.tr.top(s) in self.tarif_bor:
            return self.tr.top(s)
        for k in self.tarif_bor:
            if difflib.SequenceMatcher(None, s, k).ratio() >= 0.85:
                return k
        return None

    def rost(self, atama: str, tarif: str):
        a, t = self._atama(atama), self._tarif(tarif)
        if a is None or t is None:
            return None
        return (a, t) in self.juft


# ------------------------------------------------------------------ bitta savol

SAVOL_SOZI = re.compile(r"^(Kim|Nima|Qanday|Qaysi|Qachon|Qayerda|Qayerga|Nechta|Qancha|Nega|Nima uchun)\b", re.I)
RIM = re.compile(r"^(IV|III|II|I)\.\s+(.*)$")
RAQAM = re.compile(r"^([1-4])\.\s+(.*)$")
HARF = re.compile(r"^([a-d])\)\s+(.*)$")


def tekshir(x: dict, F: Faktlar) -> tuple[list[str], list[str], dict]:
    fail, review, izoh = [], [], {}
    opt = {k: str(x[k]).strip() for k in "ABCD"}
    kalit = str(x["Kalit"]).strip()
    if skelet(opt.get(kalit, "")) != skelet(str(x["To‘g‘ri javob"])):
        fail.append("KEY_MISMATCH")
    if len({skelet(v) for v in opt.values()}) != 4:
        fail.append("OPTIONS_DUPLICATE")
    stem = str(x["Savol"])
    tur = x["Savol_turi"]
    # Jadval sarlavhasi atama bo'lib tushgan («Kim qurgan — …», «Nima bo‘lgan», «Qanday qo‘llanilgan»)
    chap_qismlar = [juftlik(v)[0] for v in opt.values() if juftlik(v)]
    chap_qismlar += [m.group(2).split(" — ")[0] for q in stem.split("\n")
                     for m in [RIM.match(q.strip()) or RAQAM.match(q.strip())] if m]
    if tur in ODDIY_TESKARI:
        chap_qismlar += list(opt.values())
    if any(SAVOL_SOZI.match(c) for c in chap_qismlar):
        fail.append("HEADER_AS_TERM")
    for v in opt.values():
        j = juftlik(v)
        if j and " — " in j[1]:
            review.append("NESTED_PAIR_TEXT")
            break
    if tur in ODDIY_TESKARI | ODDIY_TOGRI:
        jav = skelet(str(x["To‘g‘ri javob"]))
        if len(jav) >= 5 and jav in skelet(stem.split("?", 1)[-1] if tur in ODDIY_TESKARI else stem):
            review.append("ANSWER_IN_STEM")
        return fail, review, izoh

    def hisobla(togri_variantlar: list[str]):
        if not togri_variantlar:
            fail.append("NO_CORRECT")
        elif len(togri_variantlar) > 1:
            fail.append("MULTIPLE_CORRECT")
        elif togri_variantlar[0] != kalit:
            fail.append("KEY_WRONG")
        izoh["computed"] = togri_variantlar

    if tur in ("TO‘G‘RI_JUFTLIK", "NOTO‘G‘RI_JUFTLIK", "KOMPLEKS_NOTO‘G‘RI_JUFTLIK"):
        rostlik = {}
        for k, v in opt.items():
            j = juftlik(v)
            rostlik[k] = F.rost(*j) if j else None
        izoh["pairs"] = rostlik
        if None in rostlik.values():
            review.append("UNVERIFIABLE_PAIR")
            if tur == "TO‘G‘RI_JUFTLIK" and rostlik.get(kalit) is False:
                fail.append("KEY_WRONG")
            if tur != "TO‘G‘RI_JUFTLIK" and rostlik.get(kalit) is True:
                fail.append("KEY_WRONG")
            return fail, review, izoh
        hisobla([k for k, r in rostlik.items() if r is (tur == "TO‘G‘RI_JUFTLIK")])
    elif tur in ("UCH_HUKM_TAHLILI", "TO‘RT_HUKM_TAHLILI", "IKKI_TO‘G‘RI_JUFTLIK"):
        hukm = {}
        for q in stem.split("\n"):
            m = RIM.match(q.strip())
            if m:
                j = juftlik(m.group(2))
                hukm[m.group(1)] = F.rost(*j) if j else None
        izoh["statements"] = hukm
        togri = {r for r, v in hukm.items() if v}
        toplam = {k: set(re.findall(r"\b(IV|III|II|I)\b", v)) for k, v in opt.items()}
        if len({frozenset(s) for s in toplam.values()}) != 4:
            fail.append("OPTIONS_EQUIVALENT")
        if None in hukm.values() or not hukm:
            review.append("UNVERIFIABLE_PAIR")
            return fail, review, izoh
        hisobla([k for k, s in toplam.items() if s == togri])
    elif tur in ("MOSLASHTIRISH_3", "MOSLASHTIRISH_4"):
        chap, ong = {}, {}
        for q in stem.split("\n"):
            q = q.strip()
            if RAQAM.match(q):
                chap[RAQAM.match(q).group(1)] = RAQAM.match(q).group(2)
            elif HARF.match(q):
                ong[HARF.match(q).group(1)] = HARF.match(q).group(2)
        if len({skelet(v) for v in ong.values()}) != len(ong):
            fail.append("MATCH_TARGET_DUPLICATE")
        xarita = {}
        for k, v in opt.items():
            d = dict(re.findall(r"([1-4])\s*-\s*([a-d])", v))
            xarita[k] = d
            if set(d) != set(chap) or len(set(d.values())) != len(d) or set(d.values()) != set(ong):
                fail.append(f"MAPPING_INVALID:{k}")
        if len({tuple(sorted(d.items())) for d in xarita.values()}) != 4:
            fail.append("OPTIONS_EQUIVALENT")
        togri = {}
        for n, atama in chap.items():
            mos = [h for h, t in ong.items() if F.rost(atama, t)]
            noaniq = [h for h, t in ong.items() if F.rost(atama, t) is None]
            if len(mos) == 1 and not noaniq:
                togri[n] = mos[0]
        izoh["computed_mapping"] = togri
        if len(togri) != len(chap):
            review.append("UNVERIFIABLE_PAIR")
            if any(xarita[kalit].get(n) != h for n, h in togri.items()):
                fail.append("KEY_WRONG")
            return fail, review, izoh
        hisobla([k for k, d in xarita.items() if d == togri])
    else:
        review.append(f"UNKNOWN_TYPE:{tur}")
    return fail, review, izoh


# ------------------------------------------------------------------ asosiy

def main():
    yozuv, mavzular = oqi()
    guruh = collections.defaultdict(list)
    for x in yozuv:
        guruh[(int(x["Sinf"]), mavzu_id(x["Mavzu_ID"]))].append(x)
    bet_kesh: dict[str, dict[int, str]] = {}
    items = []
    for (sinf, mid), qatorlar in sorted(guruh.items()):
        F = Faktlar(qatorlar)
        pdf = PDF[qatorlar[0]["Fan"]].format(s=sinf)
        if pdf not in bet_kesh:
            import fitz
            n = len(fitz.open(str(ILDIZ / pdf)))
                # PDF jadvalida katakchalar matni boshqa tartibda keladi — parcha so'z qamrovi bilan tekshiriladi
            bet_kesh[pdf] = {p: {skelet(w) for w in re.findall(r"\w+", t.replace("ϐ", "f")) if len(skelet(w)) >= 3}
                             for p, t in bet_matnlari(pdf, 1, n).items()}
        betlar = bet_kesh[pdf]
        a, b = mavzular[(sinf, mid)]["bet"]
        oraliq = set().union(*(betlar.get(p, set()) for p in range(a, b + 1)))

        def qamrov(parcha: str, sozlar: set) -> float:
            p = [skelet(w) for w in re.findall(r"\w+", parcha) if len(skelet(w)) >= 3]
            return sum(1 for w in p if w in sozlar) / len(p) if p else 1.0
        variant_toplam = collections.Counter(frozenset(skelet(str(x[k])) for k in "ABCD") for x in qatorlar
                                             if x["Savol_turi"] in ODDIY_TESKARI)
        for x in qatorlar:
            fail, review, izoh = tekshir(x, F)
            warn = []
            if x["Savol_turi"] in ODDIY_TESKARI and variant_toplam[frozenset(skelet(str(x[k])) for k in "ABCD")] >= 4:
                warn.append("ELIMINATION_GROUP")
            # manba parchalari
            parchalar = [p for p in str(x["Manba_parcha"] or "").split(" | ") if p.strip()]
            sahifalar = [int(s) for s in re.findall(r"\d+", str(x["Manba_beti"] or ""))]
            topilmadi = sahifa_xato = 0
            for p in parchalar:
                if any(qamrov(p, betlar.get(s + d, set())) >= 0.85 for s in sahifalar for d in (-1, 0, 1)):
                    continue
                if qamrov(p, oraliq) >= 0.85:
                    sahifa_xato += 1
                else:
                    topilmadi += 1
            if topilmadi:
                fail.append(f"EXCERPT_NOT_IN_SOURCE:{topilmadi}/{len(parchalar)}")
            elif sahifa_xato:
                review.append(f"EXCERPT_PAGE_MISMATCH:{sahifa_xato}")
            brend = {"stem": brendla(x["Savol"]), **{k: brendla(x[k]) for k in "ABCD"}}
            # Excel matnida bo'shliqlar yo'qolgan («uO‘rtaOsiyojadidchilikharakati…») — kartadan chiqib ketadi va o'qilmaydi
            if any(len(w) >= 28 for t in brend.values() for w in re.findall(r"[\w‘’]+", t)):
                fail.append("GLUED_WORDS")
            for maydon, matn in brend.items():
                if QOLDIQ.search(matn):
                    review.append(f"SOURCE_OR_BRAND_TEXT:{maydon}")
            holat = "FAIL" if fail else ("REVIEW" if review else "PASS")
            items.append({
                "item_id": f"T5D_G{sinf:02d}_M{mid}_Q{int(x['Savol_№']):02d}", "grade": sinf, "topic_id": mid,
                "topic_name": x["Mavzu"], "subject": x["Fan"], "n": int(x["Savol_№"]), "difficulty": x["Qiyinlik"],
                "difficulty_code": int(x["Qiyinlik_kodi"]), "question_type": x["Savol_turi"], "key": x["Kalit"],
                "brand": brend, "brand_changed": brend["stem"] != str(x["Savol"]).strip(),
                "original": {"stem": x["Savol"], **{k: x[k] for k in "ABCD"}, "answer": x["To‘g‘ri javob"]},
                "source_pdf": pdf, "source_pages": sahifalar, "source_excerpts": parchalar,
                "status": holat, "fail": fail, "review": review, "warn": warn, "check": izoh,
            })
    CHIQ.mkdir(parents=True, exist_ok=True)
    (CHIQ / "items.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    kod = lambda royxat: collections.Counter(c.split(":")[0] for i in items for c in i[royxat])  # noqa: E731
    summary = {
        "total": len(items), "topics": len(guruh), "status": dict(collections.Counter(i["status"] for i in items)),
        "status_by_grade": {g: dict(collections.Counter(i["status"] for i in items if i["grade"] == g))
                            for g in sorted({i["grade"] for i in items})},
        "status_by_difficulty": {d: dict(collections.Counter(i["status"] for i in items if i["difficulty"] == d))
                                 for d in ("Juda oson", "Oson", "O‘rta", "Qiyin", "Juda qiyin")},
        "status_by_type": {t: dict(collections.Counter(i["status"] for i in items if i["question_type"] == t))
                           for t in sorted({i["question_type"] for i in items})},
        "fail_codes": dict(kod("fail")), "review_codes": dict(kod("review")), "warn_codes": dict(kod("warn")),
        "brand_text_changed": sum(i["brand_changed"] for i in items),
    }
    (CHIQ / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(CHIQ / "qa_report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "sinf", "mavzu", "n", "qiyinlik", "tur", "holat", "fail", "review", "warn", "savol (brend)"])
        for i in items:
            w.writerow([i["item_id"], i["grade"], i["topic_id"], i["n"], i["difficulty"], i["question_type"], i["status"],
                        ";".join(i["fail"]), ";".join(i["review"]), ";".join(i["warn"]), i["brand"]["stem"]])
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
