#!/usr/bin/env python3
"""Claude agentlari uchun geografiya test yordamchisi (12.12).
  python3 geo_agent.py qolgan            — tayyor bo'lmagan mavzular (oxiridan)
  python3 geo_agent.py ol <kod>          — yozish uchun to'liq topshiriq (qoida+format+manba)
  python3 geo_agent.py yoz <kod> <fayl>  — bloklarni JSON ga o'girib tekshiradi; OK bo'lsa natijaga yozadi
"""
import json, subprocess, sys, re
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/opt/claude-navbat/manba/test")
import tezkor as t
CHIQ = Path("/opt/claude-navbat/ish/geografiya_codex/natija/geografiya/json")
TMP = Path("/opt/claude-navbat/ish/geo_agent"); TMP.mkdir(exist_ok=True)
def mv():
    return json.loads(subprocess.run([sys.executable, str(t.T_DIR / "mavzular.py"), "geografiya"], capture_output=True, text=True).stdout)
def holat():
    return json.load(open("/opt/claude-navbat/ish/geografiya_tezkor/tezkor_holat.json"))
def qolgan():
    h = holat(); M = mv()
    return [m for m in M if h.get(m["mavzu_kodi"]) != "OK" and not (CHIQ / f"{m['mavzu_kodi']}.json").exists()]
def manba(m):
    xr = json.loads((t.T_DIR / "xarita_geografiya.json").read_text())
    x = xr.get(m["mavzu_kodi"])
    if not x: return None, None, None
    pg = t.sahifalar(t.KITOB / x["fayl"]); a, b = x["bet"]; b = min(len(pg), max(b, a + 4))
    return f"MANBA ({a}–{b}-betlar):\n{t.betlar_matni(pg, a, b)}", f"{t.GEO_NOM.get(x['fayl'], x['fayl'])}, {a}–{b}-betlar", (a, b)
cmd = sys.argv[1]
if cmd == "qolgan":
    q = qolgan()[::-1]; print(len(q)); print("\n".join(f"{m['mavzu_kodi']}\t{m['mavzu']}" for m in q))
elif cmd == "ol":
    m = next(m for m in mv() if m["mavzu_kodi"] == sys.argv[2]); mb, _, _ = manba(m)
    if not mb: sys.exit("manba topilmadi")
    print(f"{t.QOIDA['umumiy']}\n{t.QOIDA['geografiya']}\n\n{t.FORMAT}\n\nMAVZU: «{m['mavzu']}» ({m['bolim']}). <bet> — manbadagi bet raqami.\n"
          "Har darajada AYNAN 20 ta test (jami 100). R: va T: ixtiyoriy (geografiyada 3–6 ta jadval tavsiya).\n\n" + mb)
elif cmd == "yoz":
    kod = sys.argv[2]; m = next(m for m in mv() if m["mavzu_kodi"] == kod)
    T = t.bloklar(Path(sys.argv[3]).read_text())
    kor = set(); T = [x for x in T if not (t.nrm(x["savol"]) in kor or kor.add(t.nrm(x["savol"])))]
    c = Counter(x["daraja"] for x in T); kam = {d: 20 - c.get(d, 0) for d in range(1, 6) if c.get(d, 0) < 20}
    if kam: sys.exit(f"KAM: {kam} (takrorsiz son: {dict(c)})")
    T.sort(key=lambda x: x["daraja"]); T = [x for d in range(1, 6) for x in [q for q in T if q["daraja"] == d][:20]]
    _, nomi, _ = manba(m); j = t.jsonga(m, T, nomi)
    p = TMP / f"{kod}.json"; p.write_text(json.dumps(j, ensure_ascii=False, indent=1))
    ok, xato, umumiy = t.tekshir(p)
    if ok:
        (CHIQ / f"{kod}.json").write_text(p.read_text()); print("OK", kod)
    else:
        print("XATO", umumiy[:5]); [print(f"#{k}: {v}") for k, v in list(xato.items())[:30]]; sys.exit(1)
