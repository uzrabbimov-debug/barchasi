#!/usr/bin/env python3
"""Har mavzu uchun ish materiallarini tayyorlaydi: ish_mat/NN/{darslik.txt,qollanma.txt,asl.json}."""
import json, re, glob, os
ASOS = "/opt/claude-navbat/ish/5"
ASL = "/opt/claude-navbat/ish/tarix_tezkor/natija/tarix/json"
DARS = json.load(open("/opt/claude-navbat/manba/tarix_uzzehn/darslik/11-sinf.json", encoding="utf-8"))
QOL = "/opt/claude-navbat/manba/tarix_uzzehn/qollanma"
for n in range(1, 24):
    kod = f"trd_11_{n:03d}"
    p = f"{ASOS}/ish_mat/{n:02d}"; os.makedirs(p, exist_ok=True)
    a = json.load(open(f"{ASL}/{kod}.json", encoding="utf-8"))
    for i, t in enumerate(a["testlar"], 1):
        t["asl_id"] = f"{kod}#{i:03d}"
    json.dump(a, open(f"{p}/asl.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    d = next(x for x in DARS if x["kod"] == kod)
    m = re.sub(r"\n(\d{1,3})\n", lambda g: f"\n[bet {g.group(1)}]\n", "\n" + d["matn"])
    open(f"{p}/darslik.txt", "w", encoding="utf-8").write(
        f"# {d['nom']} — darslik betlari {d['bet']}–{d['oxiri']}\n# Izoh: [bet N] belgisi — shu belgidan KEYINGI matn (keyingi belgigacha) N-betda.\n{m}")
    q = sorted(glob.glob(f"{QOL}/mavzu-{a['mavzu_id']}_*.txt"), key=os.path.getsize)[-1]
    open(f"{p}/qollanma.txt", "w", encoding="utf-8").write(open(q, encoding="utf-8").read())
    print(kod, a["mavzu_id"], len(m), os.path.getsize(q))
