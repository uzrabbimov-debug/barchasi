#!/usr/bin/env python3
"""Ixcham matndan mavzu JSON'ini quradi: python3 qur.py manba.txt natija/tarix/json/<kod>.json

Manba fayli formati:
  #kod: trd_6_001
  #manba: 6-sinf. Tarix. Qadimgi dunyo (maktab darsligi)
  ## <daraja> | <tur> | <bet>
  S: savol matni
  + to‘g‘ri javob
  - adashtiruvchi (3 ta)
  I: izoh
Kalit harflari har darajada aralashtirilib, 5 tadan teng taqsimlanadi (urug‘ — mavzu kodi).
"""
import json, random, re, sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
mv = {m["mavzu_kodi"]: m for m in json.load(open(Path(__file__).with_name("mavzular.json")))}
meta, testlar, t = {}, [], None
for line in src.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line:
        continue
    if line.startswith("## "):
        d, tur, bet = [x.strip() for x in line[3:].split("|")]
        t = {"daraja": int(d), "tur": tur, "bet": bet, "to": None, "xato": []}
        testlar.append(t)
    elif line.startswith("#"):
        k, v = line[1:].split(":", 1)
        meta[k.strip()] = v.strip()
    elif line.startswith("S:"):
        t["savol"] = line[2:].strip()
    elif line.startswith("+"):
        t["to"] = line[1:].strip()
    elif line.startswith("-"):
        t["xato"].append(line[1:].strip())
    elif line.startswith("I:"):
        t["izoh"] = line[2:].strip()
    else:
        t["savol"] += " " + line          # savolning davomi

kod = meta["kod"]
m = mv[kod]
rnd = random.Random(kod)
natija = []
for d in range(1, 6):
    q = [x for x in testlar if x["daraja"] == d]
    assert len(q) <= 20, f"{d}-darajada {len(q)} ta test (20 dan ko‘p)"
    harflar = list("ABCD" * 5)[:len(q)]
    rnd.shuffle(harflar)
    for x, h in zip(q, harflar):
        assert x["to"] and len(x["xato"]) == 3, f"{d}-daraja: {x.get('savol','')[:60]} — variantlar soni xato"
        xato = x["xato"][:]
        rnd.shuffle(xato)
        v = {}
        for hh in "ABCD":
            v[hh] = x["to"] if hh == h else xato.pop()
        natija.append({"daraja": d, "tur": x["tur"], "savol": x["savol"], **v, "kalit": h,
                       "izoh": x["izoh"], "manba_bet": x["bet"], "tekshiruv": None})
f = {"mavzu_id": m["mavzu_id"], "mavzu_kodi": kod, "mavzu": m["mavzu"], "bolim": m["bolim"],
     "manba": meta.get("manba", ""), "testlar": natija}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf-8")
print(kod, len(natija), "ta test yozildi")
