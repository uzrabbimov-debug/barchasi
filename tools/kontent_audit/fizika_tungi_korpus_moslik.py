# -*- coding: utf-8 -*-
"""FIZIKA — bank yozuvlarini manba korpusida qidirish (bet darajasida).

Kirish:  data/rebuild/fizika_bank.db, data/rebuild/fizika_korpus/
         sahifalar.jsonl (fizika_korpus.py yasaydi) + tuzilgan manbalar:
           fanlar/fizika/testlar/**/savollar.json  (DTM 2019, bet raqami bilan)
           data/rebuild/fizika_oraliq_savollar.jsonl (Ruziyev nazorat DOCX)
           bankdagi INOVA yozuvlari (inova:INNOVA_NNN:M — provenansi bor)
Chiqish: data/rebuild/fizika_moslik.jsonl — har bank yozuvi uchun eng
         kuchli dalil.

Dalil darajalari (kuchlidan kuchsizga):
  STRUCT_STEM_OPTIONS  tuzilgan manbada savol ham, variantlar to'plami ham
                       AYNAN teng
  PAGE_STEM_OPTIONS    manba betida savol matni to'liq uchraydi va har bir
                       variant savoldan keyingi oynada uchraydi
  STRUCT_STEM_ONLY     tuzilgan manbada savol teng, variantlar farq qiladi
  PAGE_STEM_ONLY       betda savol to'liq, variantlar tasdiqlanmadi
  PAGE_NEAR            savolning 5 bo'lagidan >=3 tasi bitta betda (fuzzy)
  NONE                 hech narsa
Faqat birinchi ikkitasi «EXACT» hisoblanadi.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_tungi_moslik import (  # noqa: E402
    norm, norm_xarita, xom_variantlar)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
SH = 16          # bo'lak uzunligi
MIN_STEM = 24    # bundan qisqa savol matni «exact» bo'la olmaydi


def bolaklar(s: str) -> list[str]:
    if len(s) < SH:
        return []
    n = len(s) - SH
    joylar = sorted({0, n // 4, n // 2, 3 * n // 4, n})
    return [s[j:j + SH] for j in joylar]


def variantlar_json(oj: str) -> list[tuple[str, str]]:
    try:
        return [(o.get("id", ""), o.get("text", "")) for o in json.loads(oj or "[]")]
    except Exception:
        return []


def tuzilgan_manbalar(bank: sqlite3.Connection) -> list[dict]:
    """Tuzilgan (savol darajasida ajratilgan) manba yozuvlari."""
    out = []
    for f in sorted((ILDIZ / "fanlar/fizika/testlar").rglob("savollar.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for s in d.get("savollar", []):
            v = [(h, s.get(f"variant_{h.lower()}") or "") for h in "ABCDE"
                 if s.get(f"variant_{h.lower()}")]
            out.append({
                "oila": "DTM_2019_TUZILGAN",
                "fayl": str(f.relative_to(ILDIZ)).replace("\\", "/"),
                "joy": f"{d.get('manba', '')} | {s.get('kalit')} | bet {s.get('manba_bet')}",
                "bet": s.get("manba_bet"),
                "stem": s.get("matn", ""), "variantlar": v,
                "kalit": s.get("javob") or "",
                "daraja": s.get("daraja"),
            })
    oraliq = Path("data/rebuild/fizika_oraliq_savollar.jsonl")
    for q in (json.loads(x) for x in oraliq.open(encoding="utf-8")):
        out.append({
            "oila": "RUZIYEV_NAZORAT_TUZILGAN",
            "fayl": q["fayl"].replace("\\", "/"),
            "joy": f"{q['test']} | blok {q['blok']} | {q['raqam']}-savol",
            "bet": None, "stem": q["stem"],
            "variantlar": list(zip(q["harflar"], q["variantlar"])),
            "kalit": q.get("kalit") or "", "daraja": None,
        })
    for r in bank.execute(
            "select id, manba_xom, question_text, options_json, "
            "correct_option_id from savollar where manba_prefiksi='inova'"):
        out.append({
            "oila": "INOVA_2023_TUZILGAN",
            "fayl": "fanlar/fizika/INOVA/Innova to'plam 2023.pdf",
            "joy": f"{r[1]} (bank id {r[0]})", "bet": None,
            "stem": r[2], "variantlar": variantlar_json(r[3]),
            "kalit": r[4] or "", "daraja": None, "inova_id": r[0],
        })
    return out


def vset(vs) -> frozenset:
    return frozenset(n for n in (norm(t) for _, t in vs) if n)


def main() -> int:
    bank = sqlite3.connect("data/rebuild/fizika_bank.db")
    yozuvlar = []
    for r in bank.execute(
            "select id, question_text, options_json, correct_option_id, "
            "tasnif, karantin_sababi from savollar where manba_prefiksi='bank'"):
        yozuvlar.append({"id": r[0], "stem": r[1],
                         "variantlar": variantlar_json(r[2]),
                         "kalit": r[3], "tasnif": r[4], "sabab": r[5]})
    print("bank yozuv:", len(yozuvlar))

    # ── 1. Tuzilgan manbalar ─────────────────────────────────────────
    tuz = tuzilgan_manbalar(bank)
    print("tuzilgan manba yozuvi:", len(tuz))
    tuz_idx = defaultdict(list)
    for i, t in enumerate(tuz):
        t["n"] = norm(t["stem"])
        t["vs"] = vset(t["variantlar"])
        if len(t["n"]) >= MIN_STEM:
            tuz_idx[t["n"]].append(i)
    natija = {}
    for y in yozuvlar:
        y["n"] = norm(y["stem"])
        y["vs"] = vset(y["variantlar"])
        dalillar = []
        for i in tuz_idx.get(y["n"], []):
            t = tuz[i]
            daraja = ("STRUCT_STEM_OPTIONS" if y["vs"] and y["vs"] == t["vs"]
                      else "STRUCT_STEM_ONLY")
            dalillar.append({
                "daraja": daraja, "oila": t["oila"], "fayl": t["fayl"],
                "joy": t["joy"], "bet": t["bet"],
                "manba_variantlar": t["variantlar"],
                "manba_kalit": t["kalit"], "manba_daraja": t["daraja"],
                "inova_id": t.get("inova_id")})
        natija[y["id"]] = dalillar

    # ── 2. Bet korpusi ──────────────────────────────────────────────
    bolak_idx = defaultdict(set)
    for j, y in enumerate(yozuvlar):
        if len(y["n"]) >= MIN_STEM:
            for b in bolaklar(y["n"]):
                bolak_idx[b].add(j)
    sahifalar = [json.loads(x) for x in
                 open("data/rebuild/fizika_korpus/sahifalar.jsonl", encoding="utf-8")]
    print("bet:", len(sahifalar))
    nsah = []
    for s in sahifalar:
        n, xar = norm_xarita(s["matn"])
        nsah.append((n, xar))
    osh = defaultdict(lambda: defaultdict(int))  # yozuv -> bet -> bo'lak hit
    for bi, (n, _) in enumerate(nsah):
        korildi = set()
        for k in range(0, len(n) - SH + 1):
            js = bolak_idx.get(n[k:k + SH])
            if js:
                for j in js:
                    if (j, k) not in korildi:
                        korildi.add((j, k))
                        osh[j][bi] += 1
        if bi % 2000 == 0:
            print("  bet", bi, flush=True)

    for j, betlar in osh.items():
        y = yozuvlar[j]
        stem = y["n"]
        yn = [norm(t) for _, t in y["variantlar"]]
        for bi, hit in sorted(betlar.items(), key=lambda x: -x[1])[:12]:
            s = sahifalar[bi]
            n, xar = nsah[bi]
            # keyingi bet ham qo'shiladi (savol bet chegarasida uzilishi mumkin)
            if bi + 1 < len(sahifalar) and sahifalar[bi + 1]["fayl"] == s["fayl"]:
                n2, xar2 = nsah[bi + 1]
                xom = s["matn"] + "\n" + sahifalar[bi + 1]["matn"]
                sil = len(s["matn"]) + 1
                n_t = n + n2
                xar_t = xar + [x + sil for x in xar2]
            else:
                xom, n_t, xar_t = s["matn"], n, xar
            pos = n_t.find(stem)
            if pos < 0:
                if hit >= 3:
                    natija[y["id"]].append({
                        "daraja": "PAGE_NEAR", "oila": s["oila"],
                        "fayl": s["fayl"], "bet": s["bet"],
                        "joy": f"bet {s['bet']} ({hit}/5 bo'lak)"})
                continue
            oxir = pos + len(stem)
            # TOR oyna: variantlar yig'indi uzunligining 2 barobari + 60.
            # Keng oynada keyingi savolning variantlari ham tushib qolardi.
            oyna = n_t[oxir: oxir + 2 * sum(map(len, yn)) + 60]
            topilgan = sum(1 for v in yn if v and v in oyna)
            xom_bosh = xar_t[oxir - 1] + 1 if oxir - 1 < len(xar_t) else len(xom)
            xom_oyna = xom[xom_bosh: xom_bosh + 900]
            mv = xom_variantlar(xom_oyna)
            mv_teng = bool(y["vs"]) and vset(mv) == y["vs"]
            oyna_hammasi = bool(yn) and all(yn) and topilgan == len(yn)
            daraja = ("PAGE_STEM_OPTIONS" if (mv_teng or oyna_hammasi)
                      else "PAGE_STEM_ONLY")
            usul = ("AJRATILGAN_VARIANTLAR_TENG" if mv_teng else
                    "TOR_OYNADA_HAMMA_VARIANT" if oyna_hammasi else
                    f"VARIANT_TASDIQLANMADI {topilgan}/{len(yn)}")
            natija[y["id"]].append({
                "daraja": daraja, "oila": s["oila"], "fayl": s["fayl"],
                "bet": s["bet"],
                "joy": f"bet {s['bet']}" if s["bet"] else "DOCX",
                "variant_tasdiq": f"{topilgan}/{len(yn)}", "usul": usul,
                "manba_variantlar": mv,
                "xom_parcha": xom[xar_t[pos]: xom_bosh + 300][:700],
                # Savoldan KEYINGI xom matn — javob/izoh qidirish faqat shu yerda
                # (savolning o'zidagi «javobni toping» so'zi dalil emas).
                "keyin_parcha": xom[xom_bosh: xom_bosh + 500],
                # Savoldan OLDINGI 16 belgi — «12.» savol raqamini o'qish uchun.
                "oldin_parcha": xom[max(0, xar_t[pos] - 16): xar_t[pos]]})

    with open("data/rebuild/fizika_moslik.jsonl", "w", encoding="utf-8") as f:
        for y in yozuvlar:
            f.write(json.dumps({"id": y["id"], "tasnif": y["tasnif"],
                                "sabab": y["sabab"], "stem_uzunligi": len(y["n"]),
                                "dalillar": natija[y["id"]]},
                               ensure_ascii=False) + "\n")
    from collections import Counter
    DAR = ["STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS", "STRUCT_STEM_ONLY",
           "PAGE_STEM_ONLY", "PAGE_NEAR"]
    eng = Counter()
    for y in yozuvlar:
        ds = {d["daraja"] for d in natija[y["id"]]}
        eng[(y["tasnif"], next((d for d in DAR if d in ds), "NONE"))] += 1
    for k, v in sorted(eng.items()):
        print(f"{v:>6}  {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
