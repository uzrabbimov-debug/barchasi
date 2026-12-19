# -*- coding: utf-8 -*-
"""INOVA 2023 — manbaning O'Z javob kaliti jadvallarini bo'lim bo'yicha o'qish.

INOVA to'plamida har bo'lim oxirida kalit bor: «51d 52b 53e …»
(raqam + KICHIK harf). Variantlar esa KATTA harf va qavs bilan
(«A) 6.»), shuning uchun ikkisi aralashmaydi.

Bo'lim sarlavhasi («17. Nyutonning uchinchi qonuni.») mundarijadagi
NOM bilan aniqlanadi, raqam bilan emas: kitobda 145 bo'lim, mundarijada
143 (130-dan kanonik N = kitob N+2). Kalit qatorlari joriy (oxirgi
ko'rilgan) sarlavhaga yoziladi — kalit bo'lim savollaridan KEYIN keladi.

Natija: {canonical_id: {savol_raqami: harf}} va bet dalili.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_tungi_moslik import norm  # noqa: E402

MUNDARIJA = Path("E:/soxb/testyangiloyiha/fanlar/fizika/PREMIUM_INNOVA/"
                 "00_INDEX/innova_mundarija.json")
INOVA_FAYL = "mavzularboyicha/fizika/Fizika telegramdan yigilganlar/Innova to'plam 2023 (2).pdf"
SARLAVHA = re.compile(r"^\s*(\d{1,3})\s*\.\s*(.+?)\s*$", re.M)
KALIT = re.compile(r"(?<![\w)])(\d{1,3})\s?([a-e])(?![\w)])")


def inova_kalitlari(sahifalar_yoli: str = "data/rebuild/fizika_korpus/sahifalar.jsonl"
                    ) -> tuple[dict, dict]:
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    nom_idx = {norm(m["mavzu"]): m["canonical_id"] for m in mund}
    betlar = []
    for x in open(sahifalar_yoli, encoding="utf-8"):
        s = json.loads(x)
        if s["fayl"] == INOVA_FAYL:
            betlar.append(s)
    betlar.sort(key=lambda s: s["bet"])
    kalit: dict[str, dict[int, str]] = {}
    dalil: dict[str, list[int]] = {}
    joriy = None
    for s in betlar:
        # Qatorlarni ketma-ket o'qiymiz: sarlavha va kalit tokenlari
        # bir betda aralash kelishi mumkin.
        for qator in s["matn"].splitlines():
            m = SARLAVHA.match(qator)
            if m:
                n = norm(m.group(2))
                cid = nom_idx.get(n)
                if cid is None and len(n) >= 8:
                    # Sarlavha bet oxirida ikki qatorga bo'linishi mumkin —
                    # faqat AYNAN prefiks bo'lsa qabul qilinadi.
                    mos = [c for k, c in nom_idx.items() if k.startswith(n)]
                    cid = mos[0] if len(mos) == 1 else None
                if cid:
                    joriy = cid
                    continue
            if joriy is None:
                continue
            # Kalit qatori: faqat «raqam+harf» tokenlaridan iborat qator.
            toks = KALIT.findall(qator)
            qoldiq = KALIT.sub("", qator).strip()
            if toks and not qoldiq:
                for raqam, harf in toks:
                    kalit.setdefault(joriy, {}).setdefault(int(raqam), harf.upper())
                    dalil.setdefault(joriy, [])
                    if s["bet"] not in dalil[joriy]:
                        dalil[joriy].append(s["bet"])
    return kalit, dalil


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    k, d = inova_kalitlari()
    print("bo'lim:", len(k), "kalit:", sum(len(v) for v in k.values()))
    for cid in sorted(k)[:5]:
        print(cid, len(k[cid]), d[cid])


RAQAM_OLDIN = re.compile(r"(\d{1,3})\s*\*?\s*[.)]\s*$")


def inova_joylashuv(bank, sahifalar_yoli: str =
                    "data/rebuild/fizika_korpus/sahifalar.jsonl") -> dict:
    """Har INOVA bank yozuvini kitobdagi bet + savol raqamiga bog'laydi.

    `inova:INNOVA_NNN:M` dagi M kitobdagi savol raqami EMAS (001–025
    da ayniqsa) — shuning uchun savol MATNI mundarijadagi bet oralig'ida
    qidiriladi va matn oldidagi «N.» raqami o'qiladi. Kalit: shu bo'lim
    kalit jadvalidagi N-harf; u bankdagi variantga HARF bilan emas,
    variant MATNI bilan bog'lanadi (bankda tartib boshqacha bo'lishi
    mumkin).
    """
    from tools.kontent_audit.fizika_tungi_moslik import norm_xarita, xom_variantlar
    kalit, kalit_bet = inova_kalitlari(sahifalar_yoli)
    mund = {m["canonical_id"]: m for m in json.loads(
        MUNDARIJA.read_text(encoding="utf-8"))}
    betlar = {}
    for x in open(sahifalar_yoli, encoding="utf-8"):
        s = json.loads(x)
        if s["fayl"] == INOVA_FAYL:
            betlar[s["bet"]] = s["matn"]
    kesh = {}

    def oraliq(cid):
        if cid not in kesh:
            m = mund.get(cid)
            if not m:
                kesh[cid] = None
            else:
                xom, xar, nt = "", [], ""
                for b in range(max(1, m["bet_boshi"] - 1), m["bet_oxiri"] + 2):
                    t = betlar.get(b, "")
                    n, xr = norm_xarita(t)
                    xar += [x + len(xom) for x in xr]
                    nt += n
                    xom += t + "\n"
                kesh[cid] = (xom, nt, xar)
        return kesh[cid]

    natija = {}
    for id_, mx, stem, oj, kor in bank.execute(
            "select id, manba_xom, question_text, options_json, "
            "correct_option_id from savollar where manba_prefiksi='inova'"):
        _, cid, _m = mx.split(":")
        r = {"cid": cid, "src_raqam": None, "src_kalit": None,
             "src_kalit_bet": ",".join(map(str, kalit_bet.get(cid, []))),
             "src_variantlar": [], "bank_harfi_manba_kalitiga": None,
             "holat": ""}
        o = oraliq(cid)
        ns = norm(stem)
        if not o or len(ns) < 12:
            r["holat"] = "MATN_QISQA_YOKI_BET_YOQ"
            natija[id_] = r
            continue
        xom, nt, xar = o
        pos = nt.find(ns)
        if pos < 0 or nt.find(ns, pos + 1) >= 0:
            r["holat"] = ("MANBADA_TOPILMADI" if pos < 0
                          else "MANBADA_BIR_NECHA_JOY")
            natija[id_] = r
            continue
        xbosh = xar[pos]
        m = RAQAM_OLDIN.search(xom[max(0, xbosh - 14):xbosh])
        oxir = xar[pos + len(ns) - 1] + 1
        r["src_variantlar"] = xom_variantlar(xom[oxir: oxir + 900])
        if not m:
            r["holat"] = "RAQAM_OQILMADI"
            natija[id_] = r
            continue
        raqam = int(m.group(1))
        r["src_raqam"] = raqam
        sk = kalit.get(cid, {}).get(raqam)
        r["src_kalit"] = sk
        if not sk:
            r["holat"] = "KALIT_JADVALIDA_YOQ"
            natija[id_] = r
            continue
        mv = dict(r["src_variantlar"])
        if sk not in mv:
            r["holat"] = "KALIT_HARFI_VARIANTDA_YOQ"
            natija[id_] = r
            continue
        maqsad = norm(mv[sk])
        try:
            bankv = [(o_["id"], norm(o_["text"])) for o_ in json.loads(oj or "[]")]
        except Exception:
            bankv = []
        mos = [h for h, t in bankv if t and t == maqsad]
        if len(mos) == 1:
            r["bank_harfi_manba_kalitiga"] = mos[0]
            r["holat"] = ("KALIT_MANBAGA_MOS" if mos[0] == kor
                          else "KALIT_MANBADAN_FARQ")
        else:
            r["holat"] = ("VARIANT_MATNI_MOS_KELMADI" if not mos
                          else "VARIANT_MATNI_BIR_NECHTA")
        natija[id_] = r
    return natija
