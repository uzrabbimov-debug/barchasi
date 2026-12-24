"""Narxlar markazi: bosh sahifa ko‘rsatkichlari, mahsulot pasporti (PASS / FAIL / NOT VERIFIED), kunlik tekshiruv va administratorga qisqa xabar."""
from __future__ import annotations

import datetime as dt
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path

from . import narx as X, narx_banner as NB, narx_post as NP, narx_tizim as N
from .core import Moliya, _now

log = logging.getLogger("moliya.narx")
_NARX = re.compile(r"(?<![\d_#.])(?:19|29|39|49|58|59|69|79|89|99|119|149|199|203|219|223|249|261|299|301|319|343|349|379|399|449|499|599|899)[ _\u00a0]?000(?![\d_])")


# ───────────────────────── Bosh sahifa ─────────────────────────
def bosh(m: Moliya, fan_id=None, tur=None) -> dict:
    """Bitta ekranda: katalog, farqlar, aksiyalar, yangilanadigan post va bannerlar, uzatish xatolari, mahsuloti yozilmagan sotuvlar."""
    P = [p for p in m.con.execute("SELECT * FROM narx_mahsulot") if (not fan_id or p["fan_id"] in (fan_id, None)) and (not tur or p["tur"] == tur)]
    kf = {(p["kalit"], p["fan_id"]) for p in P}
    kal = {k for k, _ in kf}
    s = X.solishtir(m)
    farq = [r for r in s["qatorlar"] if r["farqlar"] and (r["kalit"], r["fan_id"]) in kf]
    ak = [a for a in X.aksiyalar(m) if set(a["kalitlar"]) & kal and (not fan_id or a["fan_id"] in (None, fan_id))]
    chegara = (X.hozir() + dt.timedelta(days=5)).strftime("%Y-%m-%d %H:%M")
    faol = [a for a in ak if a["holati"] == "Amalda"]
    post = [x for x in NP.eskirgan(m) if any(f["kalit"] in kal for f in x["farq"]) and (not fan_id or any((f["kalit"], fan_id) in kf for f in x["farq"]))]
    ban = [b for b in NB.royxat(m) if (b["kalit"], b["fan_id"]) in kf and b["holat"] in ("kutilmoqda", "farq")]
    xato = [dict(r) for r in m.con.execute("SELECT u.tizim,u.natija,u.vaqt FROM narx_uzatish u WHERE u.holat='xato' AND u.id>(SELECT COALESCE(MAX(id),0) FROM narx_uzatish y WHERE y.tizim=u.tizim AND y.holat='uzatildi') GROUP BY u.tizim")]
    nom = m.con.execute("""SELECT COUNT(*) n, COALESCE(SUM(r.total),0) s FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id
        WHERE e.status='posted' AND e.reversed_by_id IS NULL AND NOT EXISTS(SELECT 1 FROM narx_sotuv z WHERE z.entry_id=r.entry_id) AND (:f IS NULL OR COALESCE(r.subject_id,f.subject_id)=:f)""", {"f": fan_id or None}).fetchone()
    return {"jami": len(P), "faol": sum(p["holat"] == "faol" for p in P), "narxsiz": [p["nomi"] for p in P if p["holat"] == "narxsiz"], "arxiv": sum(p["holat"] == "arxiv" for p in P),
            "farq": len(farq), "farq_joy": sum(r["farqlar"] for r in farq), "farqlar": [{"nomi": r["nomi"], "fan": r["fan"], "narx": r["narx"], "mahsulot_id": r["mahsulot_id"], "joylar": [{"platforma": x["platforma"], "joy": x["joy"], "narx": x["narx"]} for x in r["platformalar"] if x["holat"] == "farq"]} for r in farq],
            "aksiya_faol": len(faol), "aksiya_tugayotgan": [{"nomi": a["nomi"], "oxiri": a["oxiri"]} for a in faol if a["oxiri"] and a["oxiri"] <= chegara], "post": len(post), "post_bot": sum(x["usul"] == "bot" and not m.con.execute("SELECT 1 FROM narx_post_tahrir WHERE post_id=? AND holat='tasdiqlandi'", (x["post_id"],)).fetchone() for x in post), "banner": len(ban),
            "uzatish_xato": xato, "kanal_xato": [r[0] for r in m.con.execute("SELECT nomi FROM narx_kanal WHERE xato='o‘qilmadi'")], "oqilmadi": [h["nomi"] for h in s["holat"] if not h["ok"]], "bogsiz_soni": nom["n"], "bogsiz_jami": nom["s"], "kutmoqda": m.con.execute("SELECT COUNT(*) FROM narx_taklif WHERE holat='kutilmoqda'").fetchone()[0],
            "qadalgan_tugagan": NP.qadalgan_tugagan(m), "tekshirildi": s["tekshirildi"], "nazorat": json.loads(m.setting("narx_nazorat", "null"))}


# ───────────────────────── Pasport ─────────────────────────
_BLOK = (("bot", "Bot", ("Bot",)), ("tolov", "To‘lov summasi", ("To‘lov sahifasi",)), ("admin", "Bot admini", ("Bot admini",)), ("sayt", "Sayt", ("Sayt",)), ("kanal", "Telegram kanali", ("Telegram kanali",)), ("banner", "Bot banneri", ("Bot bannerlari",)), ("reklama", "Reklama va Instagram", ("Meta reklama", "Instagram")))


def pasport(m: Moliya) -> dict:
    """Faol mahsulotlarning har biri bo‘yicha natija. FAIL — birorta joyda boshqa narx turibdi; NOT VERIFIED — xaridor ko‘radigan joylarning hech birida narx o‘qilmadi."""
    G = {(r["kalit"], r["fan_id"]): r for r in X.solishtir(m)["qatorlar"]}
    fan, out = X._fanlar(m), []
    for p in m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' ORDER BY id"):
        r = G.get((p["kalit"], p["fan_id"]))
        v = X.versiya(m, p["id"])
        t = {"katalog": "PASS" if v else "FAIL"}
        izoh = []
        for k, nom, pl in _BLOK:
            q = [x for x in (r["platformalar"] if r else []) if x["platforma"] in pl and x["holat"] != "tugagan"]
            t[k] = "—" if not q else "FAIL" if any(x["holat"] == "farq" for x in q) else "PASS"
            izoh += [f"{nom} ({x['joy']}): {x['narx'] // 100:,}".replace(",", " ") for x in q if x["holat"] == "farq"]
        if "FAIL" in t.values():
            u = "FAIL"
        elif any(t[k] == "PASS" for k in ("bot", "sayt", "tolov")):
            u = "PASS"
        else:
            u = "NOT VERIFIED"
            izoh.append("Bot va saytda sotilmaydi, narx faqat kanal e’lonida" if t["kanal"] == "PASS" else "Hech bir joyda narx ko‘rsatilmagan")
        out.append({"id": p["id"], "kod": p["kod"], "nomi": p["nomi"], "fan": fan.get(p["fan_id"]) or "Barcha fanlar", "narx": X.samarali(m, p)[0], "tekshiruv": t, "natija": u, "izoh": "; ".join(izoh)})
    return {"qatorlar": out, "jami": {k: sum(x["natija"] == k for x in out) for k in ("PASS", "FAIL", "NOT VERIFIED")}, "ustunlar": [["katalog", "Katalog"]] + [[k, n] for k, n, _ in _BLOK]}


# ───────────────────────── Qattiq yozilgan narx ─────────────────────────
def qattiq_narxlar(ildiz: str = None) -> list[dict]:
    """Bot kodida raqam bilan yozilib qolgan narxlar. Izoh, zaxira nusxa va eski tariflar jadvali hisobga olinmaydi."""
    r, out = Path(ildiz or os.environ.get("NARX_ILDIZ", "/root/uzzehn")), []
    for f in sorted((r / "bot").rglob("*.py")):
        y = f.relative_to(r).as_posix()
        if "/moliya/" in y or "__pycache__" in y or "/tests/" in y or y.endswith(("services/narxlar.py", "_yangi.py")):
            continue
        if f.parent.name == "handlers" and any((r / "bot/handlers").glob("*/" + f.name)):          # bo‘limlarga ko‘chirilgan modulning ishlatilmaydigan eski nusxasi
            continue
        hujjat = False
        for i, q in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            boshida = hujjat
            if q.count('"""') % 2:
                hujjat = not hujjat
            kod = q.split("#", 1)[0] if "\"#" not in q else q
            if boshida or hujjat or q.strip().startswith(('"""', "#")) or re.search(r"qattiq-narx:\s*ruxsat|/kirim 199000|[Mm]asalan", q):
                continue
            if _NARX.search(kod) and re.search(r"so.?m|price|narx|summa|text=|KB\(|Intensiv|kurs", kod, re.I):
                out.append({"fayl": y, "qator": i, "kod": q.strip()[:160]})
    return out


# ───────────────────────── Kunlik nazorat ─────────────────────────
def korinish() -> list[dict] | None:
    """Botning o‘z kodi ishga tushirilib, xaridor ekranidagi matn va tugmalardagi narxlar o‘qiladi. Bot muhiti bo‘lmasa None."""
    if os.environ.get("NARX_KORINISH") != "1":
        return None
    try:
        r = subprocess.run([sys.executable, "-W", "ignore", "-m", "bot.moliya.narx_korinish"], cwd=os.environ.get("NARX_ILDIZ", "/root/uzzehn"), capture_output=True, text=True, timeout=90)
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        log.exception("bot ko‘rinishi o‘qilmadi")
        return []


def nazorat(m: Moliya, kanal=True) -> dict:
    """To‘liq tekshiruv: bot, sayt, tariflar, bannerlar va kanallar qayta o‘qiladi, farqlar saqlanadi."""
    X.tekshir(m)
    kan = NP.yangila(m) if kanal and os.environ.get("NARX_KANAL") == "1" else None
    NP.tahrir_takliflari(m)
    NB.yangila(m)
    b = bosh(m)
    kor = korinish()
    kut = X.eksport(m)
    bot_farq = [] if not kor else [k for k in kor if kut.get(k["kalit"]) not in (None, k["narx"]) and k["narx"] != kut.get(k["kalit"] + "_eski")]
    try:
        qat = qattiq_narxlar()
    except OSError:
        qat = []
    kalitlar = sorted({f"{r['nomi']}|{x['platforma']}|{x['joy']}|{x['narx']}" for r in b["farqlar"] for x in r["joylar"]} | {f"bot|{k['joy']}|{k['kalit']}|{k['narx']}" for k in bot_farq} | {f"kod|{q['fayl']}|{q['kod'][:60]}" for q in qat})
    eski = json.loads(m.setting("narx_nazorat", "null")) or {}
    d = {"vaqt": _now(), "farqlar": kalitlar, "yangi": sorted(set(kalitlar) - set(eski.get("farqlar") or [])), "yopilgan": sorted(set(eski.get("farqlar") or []) - set(kalitlar)), "bot_ekrani": "o‘qilmadi" if kor == [] else "tekshirilmagan" if kor is None else f"{len(kor)} ta narx, {len(bot_farq)} ta farq",
         "qattiq": len(qat), "post": b["post"], "banner": b["banner"], "xato": [x["tizim"] for x in b["uzatish_xato"]] + b["kanal_xato"] + b["oqilmadi"], "kanal": kan and kan["oqildi"], "qadalgan": [x["kanal"] for x in b["qadalgan_tugagan"]]}
    with m.tx():
        m.set_setting("narx_nazorat", json.dumps(d, ensure_ascii=False))
        m.audit("narx_nazorati", "narx_kuzatuv", None, farq=len(kalitlar), yangi=len(d["yangi"]))
    return d


def xabar_matni(m: Moliya, d: dict) -> str | None:
    """Farq bo‘lmasa None. Uzun ro‘yxat yuborilmaydi: beshtasi va qolganining soni."""
    b = bosh(m)
    if not (d["farqlar"] or d["xato"] or b["post"] or b["bogsiz_soni"] or d["qadalgan"]):
        return None
    s = lambda t: f"{t // 100:,}".replace(",", " ")          # noqa: E731
    q = [f"🏷 <b>Narxlar nazorati</b> · {X.hozir():%d.%m.%Y}"]
    if b["farqlar"]:
        q.append(f"\nKatalogdan farq: <b>{b['farq']} ta narx, {b['farq_joy']} joyda</b>")
        for r in b["farqlar"][:5]:
            q.append(f"• {r['nomi']}: katalogda {s(r['narx'])}, " + ", ".join(f"{x['joy']} — {s(x['narx'])}" for x in r["joylar"][:3]))
        if len(b["farqlar"]) > 5:
            q.append(f"… yana {len(b['farqlar']) - 5} ta")
    if d["yangi"] and len(d["yangi"]) < len(d["farqlar"]):
        q.append(f"Bugun yangi chiqqani: {len(d['yangi'])} ta")
    for soni, matn in ((b["post"], "kanal posti yangilanishi kerak"), (b["banner"], "banner tasdiq kutmoqda"), (d["qattiq"], "joyda narx kodga qo‘lda yozilgan"), (b["bogsiz_soni"], "sotuvning mahsuloti yozilmagan")):
        if soni:
            q.append(f"▫️ {soni} ta {matn}" if "joyda" not in matn else f"▫️ {soni} {matn}")
    if d["qadalgan"]:
        q.append("📌 Tugagan aksiya hali qadab qo‘yilgan: " + ", ".join(d["qadalgan"]))
    if d["xato"]:
        q.append("⚠️ O‘qilmadi yoki yozilmadi: " + ", ".join(dict.fromkeys(d["xato"])))
    return "\n".join(q) + "\n\nBatafsil: /moliya → Narxlar markazi"


async def xabar_yubor(m: Moliya, send) -> bool:
    """Kuniga bir marta (Toshkent vaqti 09:00 dan keyin) va orada yangi farq chiqsa. Faqat narx egasiga."""
    if not N.yoqilgan():
        return False
    d = json.loads(m.setting("narx_nazorat", "null"))
    if not d:
        return False
    bugun, ohirgi = X.bugun(), json.loads(m.setting("narx_xabar", "null")) or {}
    kunlik = X.hozir().hour >= 9 and ohirgi.get("kun") != bugun
    yangi = set(d["farqlar"]) - set(ohirgi.get("farqlar") or [])
    if not kunlik and not (yangi and ohirgi):
        return False
    t = xabar_matni(m, d)
    with m.tx():                                                   # avval belgilanadi: yuborishda uzilish bo‘lsa, ikki marta ketmaydi
        m.set_setting("narx_xabar", json.dumps({"kun": bugun if kunlik else ohirgi.get("kun"), "farqlar": d["farqlar"], "vaqt": _now()}, ensure_ascii=False))
    if not t:
        return False
    ok = False
    for tg in [x.strip() for x in (m.setting("narx_tasdiqlovchi", "") or "").split(",") if x.strip().isdigit()]:
        try:
            await send(int(tg), t)
            ok = True
        except Exception:  # noqa: BLE001
            log.exception("narx xabari yuborilmadi")
    with m.tx():
        m.audit("narx_xabari", "settings", None, yuborildi=ok, farq=len(d["farqlar"]))
    return ok
