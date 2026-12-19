# -*- coding: utf-8 -*-
"""INOVA 2023 — kalit jadvallarini HUJJAT TARTIBI bo'yicha bog'lash (v2).

`fizika_inova_kalit.py` (v1) bo'lim ichidagi BIRINCHI kalit jadvalini
oladi (`setdefault`). Lekin mundarijada 143 bo'lim, kitobda 145 — ya'ni
ba'zi kanonik bo'limlar kitobning IKKI bo'limini birlashtiradi va har
birining o'z raqamlanishi (1, 2, …) va o'z kalit jadvali bor. v1 da
ikkinchi ro'yxat savollari birinchi jadvalga qarab tekshirilib, soxta
«KALIT_MANBADAN_FARQ» chiqardi (INNOVA_127, _129 ...).

v2 qoidasi (deterministik): kalit jadvali savollardan KEYIN keladi,
shuning uchun savolga hujjatda o'zidan keyin keladigan BIRINCHI jadval
tegishli. Jadval chegarasi — raqamlanish qayta boshlanishi (raqam
kamaysa yangi jadval).

Sahifa tartibi (ikki ustun) sabab oldingi bo'limning jadvali keyingi
bo'lim savollari orasiga tushishi mumkin (INNOVA_095, bet 248). Shuning
uchun jadval RO'YXAT O'RTASIGA tushgan bo'lsa (jadvaldan keyingi birinchi
savol raqami = jadvaldan oldingi eng katta savol raqami + 1, ya'ni ro'yxat
davom etyapti va jadval undan uzun) u «begona jadval» (`qabul=False`) — tashlanmaydi, lekin
savolga bog'lanmaydi.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_inova_kalit import (  # noqa: E402
    INOVA_FAYL, KALIT, MUNDARIJA, RAQAM_OLDIN, SARLAVHA)
from tools.kontent_audit.fizika_tungi_moslik import (  # noqa: E402
    norm, norm_xarita, xom_variantlar)


SAVOL_BOSHI = re.compile(r"^\s*(\d{1,3})\s*\.\s+\S")


FUNKSIYA = re.compile(r"\\(arcsin|arccos|arctg|arcctg|sin|cos|tg|ctg|tan|cot|ln|lg|log|exp)"
                      r"(?![A-Za-z])")
DARAJA_BELGI = re.compile(r"\\circ|°")
KALIT_DUM = re.compile(r"(\s+\d{1,3}\s?[a-e](?=\s|$)){2,}.*$", re.S)
KEYINGI_SAVOL = re.compile(r"\s+\d{1,3}\*?\s*\.\s+\S.*$", re.S)
RELYATSIYA = re.compile(r"[<>=≤≥≠]")
ONLIK = re.compile(r"(\d)\s*[,.]\s*(?=\d)(\d)")
JOY_TUTAR = {"(rasmda)", "rasmda", "(rasmga qarang)"}


def vnorm(t: str) -> str:
    """Variant solishtirish: `norm` + funksiya nomlari, daraja belgisi,
    munosabat belgilari (<, >, =) saqlanadi (ikki tomonga bir xil)."""
    t = FUNKSIYA.sub(lambda m: " " + m.group(1) + " ", t or "")
    t = DARAJA_BELGI.sub(" o ", t)
    # o'nlik ajratgich saqlanadi: «8,31» ≠ «831» (norm vergulni tashlaydi)
    t = t.replace("{,}", ",").replace("{.}", ".")
    t = ONLIK.sub(r"\1d\2", t)
    t = t.replace("\\le", "≤").replace("\\ge", "≥").replace("\\ne", "≠")
    qism = RELYATSIYA.split(t)
    rel = RELYATSIYA.findall(t)
    out = norm(qism[0])
    for r_, q in zip(rel, qism[1:]):
        out += r_ + norm(q)
    return out


def manba_variant_toza(t: str) -> str:
    """Manba variantiga yopishgan kalit qatori / keyingi savolni kesadi."""
    return KEYINGI_SAVOL.sub("", KALIT_DUM.sub("", t)).strip()


def kalit_moslash(bank_v: list[tuple[str, str]], src_v: list[tuple[str, str]],
                  src_kalit: str) -> tuple[str | None, str]:
    """Manba kaliti harfini bank variant harfiga deterministik o'tkazish.

    Qaytaradi: (bank_harfi yoki None, usul). Usullar (kuchlidan):
      POZITSIYA_AYNAN — hamma variant o'z o'rnida matnan teng;
      MATN_YAGONA     — kalit variant matni bankda bitta variantga teng;
      ISTISNO         — qolgan hamma variant yagona juftlashgan, bittasi qoldi;
      RASM_JOY_TUTAR  — bank variantlari «(rasmda)» (variantlar rasmda,
                        manba tartibida) va soni teng — harf bo'yicha.
    """
    b = [(h, vnorm(t)) for h, t in bank_v]
    s = [(h, vnorm(manba_variant_toza(t))) for h, t in src_v]
    sd = dict(s)
    if src_kalit not in sd:
        return None, "KALIT_HARFI_VARIANTDA_YOQ"
    if bank_v and all((t or "").strip().lower() in JOY_TUTAR for _, t in bank_v):
        if len(bank_v) == len(src_v) and [h for h, _ in bank_v] == [h for h, _ in src_v]:
            return src_kalit, "RASM_JOY_TUTAR"
        return None, "RASM_JOY_TUTAR_SON_FARQ"
    if len(b) == len(s) and all(bt and bt == st for (_, bt), (_, st) in zip(b, s)):
        idx = [h for h, _ in s].index(src_kalit)
        return b[idx][0], "POZITSIYA_AYNAN"
    maqsad = sd[src_kalit]
    mos = [h for h, t in b if t and t == maqsad]
    if len(mos) == 1 and [t for _, t in s].count(maqsad) == 1:
        return mos[0], "MATN_YAGONA"
    if len(mos) > 1:
        return None, "VARIANT_MATNI_BIR_NECHTA"
    # istisno: kalitdan boshqa manba variantlari bankda yagona juftlansa
    if len(b) == len(s):
        juft, ishlatilgan = {}, set()
        for h, t in s:
            if h == src_kalit:
                continue
            m = [bh for bh, bt in b if bt and bt == t and bh not in ishlatilgan]
            if len(m) != 1 or [x for _, x in s].count(t) != 1:
                return None, "VARIANT_MATNI_MOS_KELMADI"
            juft[h] = m[0]
            ishlatilgan.add(m[0])
        qolgan = [h for h, _ in b if h not in ishlatilgan]
        if len(qolgan) == 1:
            return qolgan[0], "ISTISNO"
    return None, "VARIANT_MATNI_MOS_KELMADI"


def variant_ustma_ust(bank_v, src_v) -> int:
    """O'z o'rnida matnan teng variantlar soni (prefiks langar himoyasi)."""
    return sum(1 for (_, bt), (_, st) in zip(bank_v, src_v)
               if vnorm(bt) and vnorm(bt) == vnorm(manba_variant_toza(st)))


def _betlar(sahifalar_yoli: str) -> dict[int, str]:
    out = {}
    for x in open(sahifalar_yoli, encoding="utf-8"):
        s = json.loads(x)
        if s["fayl"] == INOVA_FAYL:
            out[s["bet"]] = s["matn"]
    return out


UCH_XONALI = re.compile(r"^\s*(\d{3})\s*$")
YOLGIZ_HARF = re.compile(r"^\s*([a-e])\s*$")


def _qatorlar(matn: str) -> list[tuple[int, str]]:
    """Bet qatorlari (boshlanish belgisi bilan). 100 dan katta kalit raqami
    PDF da harfdan alohida qatorga tushadi («100» / «e») — faqat AYNAN shu
    shakl (yolg'iz 3 xonali son + yolg'iz a-e harf) bitta «100e» qatoriga
    qo'shiladi."""
    xom = matn.splitlines(keepends=True)
    out, belgi, i = [], 0, 0
    while i < len(xom):
        q = xom[i]
        if (i + 1 < len(xom) and UCH_XONALI.match(q) and YOLGIZ_HARF.match(xom[i + 1])):
            out.append((belgi, UCH_XONALI.match(q).group(1)
                        + YOLGIZ_HARF.match(xom[i + 1]).group(1) + " "))
            belgi += len(q) + len(xom[i + 1])
            i += 2
            continue
        out.append((belgi, q))
        belgi += len(q)
        i += 1
    return out


def kalit_jadvallari(sahifalar_yoli: str = "data/rebuild/fizika_korpus/sahifalar.jsonl"
                     ) -> dict[str, list[dict]]:
    """{cid: [{"joy": (bet, belgi), "bet": [..], "kalit": {n: harf}}, ...]}"""
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    nom_idx = {norm(m["mavzu"]): m["canonical_id"] for m in mund}
    betlar = _betlar(sahifalar_yoli)
    jad: dict[str, list[dict]] = {}
    joriy, oxirgi = None, None
    seg_max: dict[str, int] = {}
    for bet in sorted(betlar):
        for boshi, qator in _qatorlar(betlar[bet]):
            m = SARLAVHA.match(qator)
            if m:
                n = norm(m.group(2))
                cid = nom_idx.get(n)
                if cid is None and len(n) >= 8:
                    mos = [c for k, c in nom_idx.items() if k.startswith(n)]
                    cid = mos[0] if len(mos) == 1 else None
                if cid:
                    joriy, oxirgi = cid, None
                    continue
            if joriy is None:
                continue
            toks = KALIT.findall(qator)
            if not toks or KALIT.sub("", qator).strip():
                sq = SAVOL_BOSHI.match(qator)
                if sq:
                    n = int(sq.group(1))
                    oxt = jad.get(joriy, [None])[-1]
                    if oxt is not None and oxt["keyingi_savol"] is None:
                        oxt["keyingi_savol"] = n
                    seg_max[joriy] = max(seg_max.get(joriy, 0), n)
                continue
            for raqam, harf in toks:
                n = int(raqam)
                # Yangi jadval faqat raqam qayta 1 (yoki 2) dan boshlansa. Ikki
                # ustunli betda raqam kamayishi mumkin (22..46, keyin 1..21)
                # — bu o'sha jadvalning davomi.
                if oxirgi is not None and n in oxirgi["kalit"] and n > 2:
                    # tartibdan tashqari takror raqam (OCR: «22b» -> «11b») —
                    # token tashlanadi, taxmin qilinmaydi
                    oxirgi.setdefault("ocr_shubhali", []).append(f"{n}{harf}")
                    continue
                if oxirgi is None or n in oxirgi["kalit"]:
                    oxirgi = {"joy": (bet, boshi), "bet": [], "kalit": {}, "_oxirgi_n": 0,
                              "oldingi_savol_max": seg_max.get(joriy, 0),
                              "keyingi_savol": None, "sarlavha_cid": joriy}
                    seg_max[joriy] = 0
                    jad.setdefault(joriy, []).append(oxirgi)
                oxirgi["kalit"].setdefault(n, harf.upper())
                oxirgi["_oxirgi_n"] = n
                if bet not in oxirgi["bet"]:
                    oxirgi["bet"].append(bet)
    for v in jad.values():
        yigindi = 0
        for t in v:
            t.pop("_oxirgi_n", None)
            yigindi = max(yigindi, t.pop("oldingi_savol_max"))
            t["savol_max"] = yigindi
            # ro'yxat davom etadi VA jadval oldingi ro'yxatdan uzunroq
            t["qabul"] = not (yigindi and t["keyingi_savol"] == yigindi + 1
                              and max(t["kalit"]) > yigindi)
            if t["qabul"]:
                yigindi = 0
    return jad


RAQAM_ORQADA = re.compile(r"(?:^|\n)\s*(\d{1,3})\s*\*?\s*[.)]\s")


def _langarlar(ns: str, nt: str) -> tuple[list[tuple[int, int]], str]:
    """Bank savoli boshlanishining manba bo'limidagi nomzod o'rinlari.

    Qaytaradi ([(norm_pos, norm_uzunlik)], usul). Tartib (kuchlidan):
      TOLIQ_MATN   — to'liq normallashgan matn (bir yoki bir necha joy);
      PREFIKS_k    — eng uzun YAGONA prefiks (k >= 30);
      ORTA_o       — boshlanishi farq qiladi (formula): matn ichidagi birinchi
                     YAGONA 40 belgilik oyna; savol raqami orqaga qarab
                     qator boshidagi «N.» dan o'qiladi.
    """
    joy, i = [], nt.find(ns)
    while i >= 0:
        joy.append((i, len(ns)))
        i = nt.find(ns, i + 1)
    if joy:
        return joy, "TOLIQ_MATN"
    # eng uzun uchraydigan prefiks (ikkilik qidiruv: uzunroq prefiks
    # kamroq uchraydi); u yagona bo'lsagina qabul
    lo, hi = 30, len(ns) - 1
    if lo <= hi and ns[:lo] in nt:
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if ns[:mid] in nt:
                lo = mid
            else:
                hi = mid - 1
        k = lo
        i = nt.find(ns[:k])
        if nt.find(ns[:k], i + 1) < 0:
            return [(i, k)], f"PREFIKS_{k}"
    for o in range(0, max(0, len(ns) - 40) + 1, 5):
        w = ns[o:o + 40]
        if len(w) == 40:
            i = nt.find(w)
            if i >= 0 and nt.find(w, i + 1) < 0:
                return [(i, 40)], f"ORTA_{o}"
    return [], "MANBADA_TOPILMADI"


def inova_joylashuv2(bank, sahifalar_yoli: str =
                     "data/rebuild/fizika_korpus/sahifalar.jsonl") -> dict:
    """Har INOVA yozuvi: kitobdagi raqam, jadval, manba kaliti, holat."""
    jad = kalit_jadvallari(sahifalar_yoli)
    # Jadval egasi sarlavhaga bog'liq emas (ba'zi sarlavhalar mundarija
    # nomiga mos kelmaydi): hujjatdagi GLOBAL tartib ishlatiladi. Begona
    # jadval faqat o'zi uzgan ro'yxat (sarlavha_cid) uchun o'tkazib
    # yuboriladi — u oldingi bo'limning jadvali (INNOVA_094 kaliti
    # 248-betda INNOVA_095 savollari orasida).
    global_jad = sorted((t for v in jad.values() for t in v), key=lambda t: t["joy"])
    mund = {m["canonical_id"]: m for m in json.loads(MUNDARIJA.read_text(encoding="utf-8"))}
    betlar = _betlar(sahifalar_yoli)
    kesh = {}

    def oraliq(cid):
        if cid not in kesh:
            m = mund.get(cid)
            if not m:
                kesh[cid] = None
            else:
                xom, nt, xar, betjoy = "", "", [], []
                for b in range(max(1, m["bet_boshi"] - 1), m["bet_oxiri"] + 2):
                    t = betlar.get(b, "")
                    n, xr = norm_xarita(t)
                    xar += [x + len(xom) for x in xr]
                    betjoy.append((len(xom), b))
                    nt += n
                    xom += t + "\n"
                kesh[cid] = (xom, nt, xar, betjoy)
        return kesh[cid]

    def bir_joy(cid, o, pos, uz, usul, bankv, kor):
        xom, nt, xar, betjoy = o
        r = {"src_bet": None, "src_raqam": None, "jadval_no": None, "jadval_bet": "",
             "src_kalit": None, "src_variantlar": [], "bank_harfi_manba_kalitiga": None,
             "holat": "", "moslash_usuli": ""}
        xbosh = xar[pos]
        oxir = xar[pos + uz - 1] + 1
        if usul.startswith("ORTA"):
            ms = list(RAQAM_ORQADA.finditer(xom[max(0, xbosh - 400):xbosh]))
            m = ms[-1] if ms else None
            if m:
                xbosh = max(0, xbosh - 400) + m.start(1)
        else:
            m = RAQAM_OLDIN.search(xom[max(0, xbosh - 14):xbosh])
        bet_boshi, bet = max((b for b in betjoy if b[0] <= xbosh), key=lambda b: b[0])
        r["src_bet"] = bet
        # variantlar savol matni oxiridan keyin; PREFIKS/ORTA da matn oxiri
        # noma'lum — birinchi «A)» dan boshlab olinadi
        dum = xom[oxir: oxir + 1500]
        if usul != "TOLIQ_MATN":
            a = re.search(r"(?<![\w])A\)", dum)
            dum = dum[a.start():] if a else dum
        r["src_variantlar"] = xom_variantlar(dum[:900])
        if not m:
            r["holat"] = "RAQAM_OQILMADI"
            return r
        raqam = int(m.group(1))
        r["src_raqam"] = raqam
        joy = (bet, xbosh - bet_boshi)
        keyingi = [t for t in global_jad if t["joy"] > joy
                   and (t["qabul"] or t["sarlavha_cid"] != cid)]
        if not keyingi:
            r["holat"] = "KALIT_JADVALI_YOQ"
            return r
        t = keyingi[0]
        r["jadval_no"] = global_jad.index(t) + 1
        r["jadval_bet"] = ",".join(map(str, t["bet"]))
        sk = t["kalit"].get(raqam)
        r["src_kalit"] = sk
        if not sk:
            r["holat"] = "KALIT_JADVALIDA_YOQ"
            return r
        if usul != "TOLIQ_MATN":
            # qisman langar: kamida n-1 variant o'z o'rnida teng bo'lishi shart
            # («(rasmda)» joy tutar variantlar himoya bermaydi — rad).
            n_ = len(bankv)
            if n_ < 3 or variant_ustma_ust(bankv, r["src_variantlar"]) < n_ - 1:
                r["holat"] = "QISMAN_LANGAR_VARIANTLAR_MOS_EMAS"
                return r
        harf, mu = kalit_moslash(bankv, r["src_variantlar"], sk)
        r["moslash_usuli"] = mu
        if harf:
            r["bank_harfi_manba_kalitiga"] = harf
            r["holat"] = "KALIT_MANBAGA_MOS" if harf == kor else "KALIT_MANBADAN_FARQ"
        else:
            r["holat"] = mu
        return r

    natija = {}
    for id_, mx, stem, oj, kor in bank.execute(
            "select id, manba_xom, question_text, options_json, correct_option_id "
            "from savollar where manba_prefiksi='inova' order by id"):
        cid = mx.split(":")[1]
        bos = {"cid": cid, "src_bet": None, "src_raqam": None, "jadval_no": None,
               "jadval_bet": "", "src_kalit": None, "src_variantlar": [],
               "bank_harfi_manba_kalitiga": None, "holat": "", "bog_usuli": "",
               "moslash_usuli": "", "joylar_soni": 0}
        o = oraliq(cid)
        ns = norm(stem)
        if not o or len(ns) < 12:
            bos["holat"] = "MATN_QISQA_YOKI_BET_YOQ"
            natija[id_] = bos
            continue
        try:
            bankv = [(o_["id"], o_["text"]) for o_ in json.loads(oj or "[]")]
        except Exception:
            bankv = []
        joylar, usul = _langarlar(ns, o[1])
        bos["bog_usuli"], bos["joylar_soni"] = usul, len(joylar)
        if not joylar:
            bos["holat"] = usul
            natija[id_] = bos
            continue
        natijalar = [bir_joy(cid, o, p_, uz, usul, bankv, kor) for p_, uz in joylar]
        if len(natijalar) == 1:
            bos.update(natijalar[0])
        else:
            # Bir necha joy (kitobda takror savol): hal bo'lganlarning hammasi
            # BIR XIL xulosa bersa qabul, aks holda MANBADA_BIR_NECHA_JOY.
            hal = [x for x in natijalar if x["bank_harfi_manba_kalitiga"]]
            xulosa = {(x["holat"], x["bank_harfi_manba_kalitiga"]) for x in hal}
            if hal and len(xulosa) == 1:
                bos.update(hal[0])
                bos["bog_usuli"] = f"TOLIQ_MATN_{len(joylar)}_JOY_BIR_XIL"
            else:
                bos["holat"] = "MANBADA_BIR_NECHA_JOY"
        natija[id_] = bos
    return natija


if __name__ == "__main__":
    import sqlite3
    from collections import Counter
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    b = sqlite3.connect("file:data/rebuild/fizika_bank.db?mode=ro", uri=True)
    j = inova_joylashuv2(b)
    print(Counter(v["holat"] for v in j.values()))


class InovaKitob:
    """Bo'limi noma'lum yozuv (arxiv `bank:` savoli) uchun INOVA kitobining
    BUTUN matnida qidiruv — jadval tanlash qoidalari `inova_joylashuv2`
    bilan bir xil (global hujjat tartibi, begona jadval)."""

    def __init__(self, sahifalar_yoli: str = "data/rebuild/fizika_korpus/sahifalar.jsonl"):
        jad = kalit_jadvallari(sahifalar_yoli)
        self.global_jad = sorted((t for v in jad.values() for t in v), key=lambda t: t["joy"])
        betlar = _betlar(sahifalar_yoli)
        xom, nt, xar, betjoy = "", "", [], []
        for b in sorted(betlar):
            n, xr = norm_xarita(betlar[b])
            xar += [x + len(xom) for x in xr]
            betjoy.append((len(xom), b))
            nt += n
            xom += betlar[b] + "\n"
        self.o = (xom, nt, xar, betjoy)

    def kalit(self, stem: str, bank_v: list[tuple[str, str]], bank_kalit: str) -> dict:
        xom, nt, xar, betjoy = self.o
        r = {"src_bet": None, "src_raqam": None, "jadval_bet": "", "src_kalit": None,
             "src_variantlar": [], "bank_harfi_manba_kalitiga": None, "holat": "",
             "moslash_usuli": "", "bog_usuli": ""}
        ns = norm(stem)
        if len(ns) < 12:
            r["holat"] = "MATN_QISQA"
            return r
        joylar, usul = _langarlar(ns, nt)
        r["bog_usuli"] = usul
        if len(joylar) != 1:
            r["holat"] = "MANBADA_TOPILMADI" if not joylar else "MANBADA_BIR_NECHA_JOY"
            return r
        pos, uz = joylar[0]
        xbosh = xar[pos]
        oxir = xar[pos + uz - 1] + 1
        if usul.startswith("ORTA"):
            ms = list(RAQAM_ORQADA.finditer(xom[max(0, xbosh - 400):xbosh]))
            m = ms[-1] if ms else None
            if m:
                xbosh = max(0, xbosh - 400) + m.start(1)
        else:
            m = RAQAM_OLDIN.search(xom[max(0, xbosh - 14):xbosh])
        bet_boshi, bet = max((b for b in betjoy if b[0] <= xbosh), key=lambda b: b[0])
        r["src_bet"] = bet
        dum = xom[oxir: oxir + 1500]
        if usul != "TOLIQ_MATN":
            a = re.search(r"(?<![\w])A\)", dum)
            dum = dum[a.start():] if a else dum
        r["src_variantlar"] = xom_variantlar(dum[:900])
        if not m:
            r["holat"] = "RAQAM_OQILMADI"
            return r
        raqam = int(m.group(1))
        r["src_raqam"] = raqam
        joy = (bet, xbosh - bet_boshi)
        # bo'lim noma'lum: begona jadvallar (qabul=False) umuman ishlatilmaydi
        keyingi = [t for t in self.global_jad if t["joy"] > joy and t["qabul"]]
        if not keyingi:
            r["holat"] = "KALIT_JADVALI_YOQ"
            return r
        t = keyingi[0]
        r["jadval_bet"] = ",".join(map(str, t["bet"]))
        sk = t["kalit"].get(raqam)
        r["src_kalit"] = sk
        if not sk:
            r["holat"] = "KALIT_JADVALIDA_YOQ"
            return r
        if usul != "TOLIQ_MATN":
            n_ = len(bank_v)
            if n_ < 3 or variant_ustma_ust(bank_v, r["src_variantlar"]) < n_ - 1:
                r["holat"] = "QISMAN_LANGAR_VARIANTLAR_MOS_EMAS"
                return r
        harf, mu = kalit_moslash(bank_v, r["src_variantlar"], sk)
        r["moslash_usuli"] = mu
        if harf:
            r["bank_harfi_manba_kalitiga"] = harf
            r["holat"] = "KALIT_MANBAGA_MOS" if harf == bank_kalit else "KALIT_MANBADAN_FARQ"
        else:
            r["holat"] = mu
        return r
