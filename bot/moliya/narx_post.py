"""Kanallardagi narxli postlar: mahsulotga bog‘lash, eskirganini topish, tasdiqdan keyin tahrirlash, yangi e’lon matnini katalogdan yig‘ish.

Qoidalar:
  • post faqat egasi tasdiqlagandan keyin va NARX_POST_TAHRIR=1 bo‘lsa tahrirlanadi, matnda faqat narx raqami almashadi;
  • tarixiy post va tugagan aksiyaga tegilmaydi;
  • bot tahrirlay olmaydigan (huquqi yo‘q, maxsus emoji, chegirma juftligi) post odamga vazifa bo‘ladi.
"""
from __future__ import annotations

import html as H
import json
import logging
import os
import re
import urllib.request

from .core import Moliya, MoliyaError, _now

log = logging.getLogger("moliya.narx")
KANALLAR = [("karimovtarixchi", "Tarix kanali", 5, 1), ("ruziyevakramfizika1", "Fizika kanali", 4, 1), ("geograffurqat", "Geografiya kanali", 9, 1), ("onatilimsuz", "Ona tili kanali", 8, 1),
            ("uzzehnms", "Matematika kanali", 1, 0), ("uzzehnmilliysertifikat", "UZZEHN kanali", None, 1), ("biologiyauzzehn", "Biologiya kanali", 7, 0), ("topsxemainstan1", "Ustozlar kanali", None, 0)]
YOPIQ = "veb-ko‘rinishi yopiq"
_SEED = os.path.join(os.path.dirname(__file__), "narx_postlar.json")
_SUM = re.compile(r"(?<![\d.,])(\d{1,3}(?:[ \u00a0\u202f.]\d{3})+|\d{2,3}(?=\s*ming\b))(?![\d])")
_FAN = {"tarix": 5, "fizika": 4, "geografiya": 9, "ona tili": 8, "matematika": 1, "biologiya": 7}


def _ap(t: str) -> str:
    return re.sub(r"[ʻʼ’'`‘]", "‘", t.replace("\u00a0", " ").replace("\u202f", " ")).casefold()


def _son(t: str) -> int:
    n = int(re.sub(r"\D", "", t))
    return n * 1000 if n < 1000 else n


def _fani(matn: str, kanal_fan):
    if kanal_fan:
        return kanal_fan
    t = _ap(matn)
    if "mustaqil o‘qish asar" in t:
        return 8
    q = {f for k, f in _FAN.items() if k in t[:400]}
    return q.pop() if len(q) == 1 else None                      # ikki fan aytilgan bo‘lsa, narx umumiy


def _kaliti(q: str, bosh: str, fan, butun: str):
    """Bitta bo‘lakdagi summa qaysi mahsulotniki. Ishonch bo‘lmasa None: post ro‘yxatga tushmaydi, taxmin qilinmaydi."""
    if re.search(r"o‘rin|1 kunlik|joyingizni band|odatda|alohida", q):
        return None
    if "olimpiada" in bosh and "narx" in q:
        return "kitob_olimpiada"
    if "attestatsiya to‘plami" in q or "attestatsiya to‘plami" in bosh and "har bir kitob" not in q:
        return "teacher_book"
    if fan == 8 and ("asar" in butun or "qo‘llanma" in butun):
        return ("toplam_asar" if "ikki to‘plam" in butun and "har biri" in q else "asar_29" if re.search(r"29 tasi|\(29 ta\)", q) else "asar_bitta" if re.search(r"bitta(si| asar)|qo‘llanmasi — har biri", q)
                else "toplam_asar" if "narxi" in q else None)
    if re.search(r"2 fan|ikki fan", q) and "premium" in butun:
        return "bot_premium_2fan"
    if "birinchi oy" in q:
        return "bot_premium_birinchi_oy"
    if re.search(r"to‘liq to‘plam|\b\d+ tasi\b|ikkalasi", q):
        return "toplam"
    if re.search(r"kitob|qo‘llanma|mock testlar", q) and "kurs" not in q.split("—")[0] and "intensiv" not in q:
        return "kitob"
    if "intensiv" in q:
        return "kurs_intensiv"
    if re.search(r"\b2 oy", q):
        return "kurs_2oy"
    if re.search(r"kurs|oyiga|/ ?oy|\b1 oy|oylik", q):
        return "kurs_oy"
    if "narx" in q or "har biri" in q:
        return "kurs_intensiv" if "intensiv" in bosh else "kurs_oy" if "kurs" in bosh else "kitob" if re.search(r"kitob|qo‘llanma", bosh) else None
    return None


def narxlar_top(matn: str, kanal_fan=None) -> list[dict]:
    """Postdagi har bir mahsulot narxi: [{kalit, fan_id, narx, eski, qator}]. `eski` — «199 000 o‘rniga 119 400» kabi juftlikdagi oldingi narx."""
    fan, out, bosh, butun, oldingi = _fani(matn, kanal_fan), [], _ap("\n".join(matn.split("\n")[:3])), _ap(matn), ""
    for q in matn.split("\n"):
        n = _ap(q)
        fq = {f for k, f in _FAN.items() if re.search(k + r"(?!ch)\w*", n)}
        qfan = fq.pop() if len(fq) == 1 and re.search(r"kitob|qo‘llanma|kurs|to‘plam|intensiv", n) else fan          # qatorda boshqa fan aytilsa, kanal fani emas, o‘sha
        S = [m for m in _SUM.finditer(q) if not re.match(r"\s*(?:ming\s*)?(?:so['ʻʼ’‘`]m\w*)?\s*(?:lik\s*)?chegirma", _ap(q[m.end():m.end() + 30])) and 5_000 <= _son(m[0]) <= 5_000_000 and (_son(m[0]) >= 10_000 or "so" in q[m.end():m.end() + 6])]
        if S and re.search(r"so‘m|ming|💰|narx|keyin oyiga|o‘rniga|chegirma", n):
            if len(S) == 2 and re.search(r"o‘rniga|→|➝|emas", n):
                k = _kaliti(n, bosh, qfan, butun) or _kaliti(oldingi, bosh, qfan, butun)
                if k:
                    a, b = sorted((_son(S[0][0]), _son(S[1][0])), reverse=True)
                    out.append({"kalit": k, "fan_id": qfan, "narx": b * 100, "eski": a * 100, "qator": q.strip()})
            else:
                chegara = [0] + [x.end() for x in re.finditer(r"[·,;|]|\((?=[^)]*\d{2,3}[ \u00a0.]\d{3})", q)] + [len(q)]
                for m in S:
                    b0, b1 = max(c for c in chegara if c <= m.start()), min(c for c in chegara if c >= m.end())
                    bolak = _ap(q[b0:b1]) if len(S) > 1 else n
                    k = "bot_premium_oy" if "keyin" in bolak and "oy" in n and "premium" in butun else _kaliti(bolak, bosh, qfan, butun)
                    if k:
                        out.append({"kalit": k, "fan_id": None if k in ("bot_premium_birinchi_oy", "bot_premium_2fan") else qfan, "narx": _son(m[0]) * 100, "eski": None, "qator": q.strip()})
        if n.strip():
            oldingi = n
    return out


# ───────────────────────── Kanalni o‘qish (ochiq sahifa: mijoz ko‘radigan ko‘rinish) ─────────────────────────
def _botga(x: str) -> tuple[str, bool]:
    """t.me/s sahifasidagi HTML → bot API qabul qiladigan HTML. Ikkinchi qiymat: maxsus emoji bormi (bot uni qayta qo‘ya olmaydi)."""
    emoji = "<tg-emoji" in x
    x = re.sub(r"<i class=\"emoji\"[^>]*><b>(.*?)</b></i>", r"\1", x, flags=re.S)
    x = re.sub(r"<br\s*/?>", "\n", x)

    def teg(m):
        yop, nom, qolgan = m[1], m[2].lower(), m[3]
        if nom == "a" and not yop:
            h = re.search(r'href="([^"]*)"', qolgan)
            return f'<a href="{h[1]}">' if h else ""
        return f"<{yop}{nom}>" if nom in ("b", "i", "u", "s", "code", "pre", "blockquote", "a") else ""
    return re.sub(r"<(/?)([a-zA-Z][\w-]*)([^>]*)>", teg, x).strip(), emoji


def oddiy(x: str) -> str:
    return H.unescape(re.sub(r"<[^>]+>", "", x))


def sahifa_oqi(sahifa: str) -> list[dict]:
    out = []
    for b in re.split(r'<div class="tgme_widget_message_wrap', sahifa)[1:]:
        k, t = re.search(r'data-post="([\w]+)/(\d+)"', b), re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.S)
        s = re.findall(r'<time datetime="([^"]+)"', b)
        if not k or not s:
            continue
        h, emoji = _botga(t[1]) if t else ("", False)
        tug = [{"text": oddiy(m[1]).strip(), "url": H.unescape(m[0])} for m in re.findall(r'<a class="tgme_widget_message_inline_button[^"]*"[^>]*href="([^"]*)"[^>]*>.*?_inline_button_text"[^>]*>(.*?)</span>', b, re.S)]
        out.append({"kanal": k[1], "xabar": int(k[2]), "sana": s[-1][:10], "html": h, "matn": oddiy(h), "media": "rasm" if "tgme_widget_message_photo" in b else "fayl" if re.search("_document|_video", b) else None, "tugmalar": tug, "emoji": int(emoji)})
    return out


def _yukla(kanal: str, oldin=None) -> str:
    asos = os.environ.get("NARX_KANAL_URL", "https://t.me/s/")
    r = urllib.request.Request(asos + kanal + (f"?before={oldin}" if oldin else ""), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(r, timeout=15) as f:
        return f.read(3_000_000).decode("utf-8", "replace")


# ───────────────────────── Reyestr ─────────────────────────
def boshla(m: Moliya) -> int:
    with m.tx():
        for u, n, f, t in KANALLAR:
            m.con.execute("INSERT OR IGNORE INTO narx_kanal(username,nomi,fan_id,tahrir) VALUES (?,?,?,?)", (u, n, f, t))
        if m.con.execute("SELECT 1 FROM narx_post").fetchone() or not os.path.exists(_SEED):
            return 0
        with open(_SEED, encoding="utf-8") as f:
            d = json.load(f)
        for u, x in d["qadalgan"].items():
            m.con.execute("UPDATE narx_kanal SET qadalgan=? WHERE username=?", (x, u))
        n = sum(_yoz(m, p) for p in d["postlar"])
        _holatlar(m)
    return n


def _yoz(m, p) -> int:
    kan = m.con.execute("SELECT * FROM narx_kanal WHERE username=?", (p["kanal"],)).fetchone()
    N = narxlar_top(p["matn"], kan["fan_id"])
    bor = m.con.execute("SELECT * FROM narx_post WHERE kanal=? AND xabar=?", (p["kanal"], p["xabar"])).fetchone()
    if not N and not bor:
        return 0
    q = (p["matn"], p.get("html"), p.get("media"), json.dumps(p.get("tugmalar") or [], ensure_ascii=False), p.get("emoji") or 0, _now())
    if bor:
        i = bor["id"]
        if bor["matn"] != p["matn"] or p.get("html"):
            m.con.execute("UPDATE narx_post SET matn=?,html=?,media=?,tugmalar=?,emoji=?,korildi=? WHERE id=?", (*q, i))
        m.con.execute("DELETE FROM narx_post_narx WHERE post_id=?", (i,))
    else:
        i = m.con.execute("INSERT INTO narx_post(matn,html,media,tugmalar,emoji,korildi,kanal,xabar,sana,holat) VALUES (?,?,?,?,?,?,?,?,?,'faol')", (*q, p["kanal"], p["xabar"], p["sana"])).lastrowid
    for t, x in enumerate(N):
        m.con.execute("INSERT INTO narx_post_narx(post_id,tartib,kalit,fan_id,narx,eski,qator) VALUES (?,?,?,?,?,?,?)", (i, t, x["kalit"], x["fan_id"], x["narx"], x["eski"], x["qator"][:300]))
    return 1


_TUGAGAN = re.compile(r"vebinar|efir davomida|chegirma bugun|bugun,? 23:59|kunlik chegirma|\b1 kun qoldi")
_OY = {n: i + 1 for i, n in enumerate("yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr".split())}


def _tugaganmi(p, bugun: str) -> bool:
    """Muddati o‘tgan aksiya, vebinar yoki «bugun»gi taklif."""
    t = _ap(p["matn"])
    yil = int(p["sana"][:4])
    muddat = []
    for k, oy in re.findall(r"(\d{1,2})-(" + "|".join(_OY) + r")[^\n]{0,40}?(?:gacha|tuga|23:59)", t):
        muddat.append(f"{yil + (_OY[oy] < int(p['sana'][5:7]) - 6)}-{_OY[oy]:02d}-{int(k):02d}")
    if muddat and max(muddat) < bugun and re.search(r"chegirma|aksiya|narx|intensiv", t):
        return True
    return bool(_TUGAGAN.search(t)) and p["sana"] < bugun


def _holatlar(m):
    """Faol: amaldagi narx davrida chiqqan, qadab qo‘yilgan yoki kanaldagi eng oxirgi narxli post. Qolgani tarixiy, unga tegilmaydi."""
    from .narx import bugun
    b, davr = bugun(), {}
    for r in m.con.execute("SELECT p.kalit,p.fan_id,v.narx,v.amal_dan,v.taklif_id FROM narx_versiya v JOIN narx_mahsulot p ON p.id=v.mahsulot_id WHERE v.amal_dan<=? AND p.holat='faol' ORDER BY v.amal_dan,v.id", (b,)):
        x = davr.setdefault((r["kalit"], r["fan_id"]), [None, r["amal_dan"]])
        if r["taklif_id"] is None and x[0] != r["narx"]:         # paneldagi tasdiq davrni yangilamaydi: eski narxli postlar tahrirga chiqishi kerak
            x[0], x[1] = r["narx"], r["amal_dan"]
    qadalgan = {(r["username"], r["qadalgan"]) for r in m.con.execute("SELECT username,qadalgan FROM narx_kanal")}
    kor = set()
    for p in m.con.execute("SELECT * FROM narx_post WHERE holat<>'ochirilgan' ORDER BY sana DESC, xabar DESC").fetchall():
        N = {tuple(r) for r in m.con.execute("SELECT kalit,fan_id FROM narx_post_narx WHERE post_id=?", (p["id"],))}
        if p["qolda"] or not N:
            continue
        h = "tugagan" if _tugaganmi(p, b) else "tarixiy"
        if h == "tarixiy":
            boshi = [davr[k][1] for k in N | {(k, None) for k, _ in N} if k in davr] or [min((v[1] for (k, _), v in davr.items() if (k, None) in N), default="9999")]
            if p["kanal"] not in kor or (p["kanal"], p["xabar"]) in qadalgan or p["sana"] >= max(boshi):
                h = "faol"
            kor.add(p["kanal"])
        m.con.execute("UPDATE narx_post SET holat=? WHERE id=?", (h, p["id"]))


def yangila(m: Moliya, sahifalar=2) -> dict:
    """Kanallarning ochiq sahifasini o‘qiydi: yangi post, tahrirlangan matn. Birinchi marta ko‘rilgan narxli post darrov katalog bilan solishtiriladi."""
    n = {"oqildi": 0, "narxli": 0, "xato": []}
    for k in m.con.execute("SELECT * FROM narx_kanal ORDER BY rowid").fetchall():
        try:
            oldin, L = None, []
            for _ in range(sahifalar):
                q = sahifa_oqi(_yukla(k["username"], oldin))
                q = [p for p in q if p["kanal"].casefold() == k["username"].casefold()]
                if not q:
                    break
                L += q
                oldin = min(p["xabar"] for p in q)
            if not L:
                with m.tx():
                    m.con.execute("UPDATE narx_kanal SET xato=? WHERE username=?", (YOPIQ, k["username"]))
                n.setdefault("yopiq", []).append(k["nomi"])
                continue
        except Exception as e:  # noqa: BLE001
            log.warning("kanal o‘qilmadi %s: %r", k["username"], e)
            with m.tx():
                m.con.execute("UPDATE narx_kanal SET xato='o‘qilmadi' WHERE username=?", (k["username"],))
            n["xato"].append(k["nomi"])
            continue
        with m.tx():
            for p in L:
                n["narxli"] += _yoz(m, {**p, "kanal": k["username"]})
            m.con.execute("UPDATE narx_kanal SET xato=NULL,oxirgi=? WHERE username=?", (_now(), k["username"]))
        n["oqildi"] += len(L)
    with m.tx():
        _holatlar(m)
    return n


# ───────────────────────── Eskirgan narx ─────────────────────────
def _joriy(m) -> dict:
    from . import narx as X
    out = {}
    for p in m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' ORDER BY id"):
        s, oddiy_, _, v = X.samarali(m, p)
        if v:
            out.setdefault((p["kalit"], p["fan_id"]), (s, oddiy_))
    return out


def _katalogda(J, k, f):
    x = J.get((k, f)) or J.get((k, None))
    if x is None and f is None:                                  # fani aytilmagan umumiy post: hamma fanda bir xil bo‘lsa
        q = {v for (a, _), v in J.items() if a == k}
        x = q.pop() if len(q) == 1 else None
    return x


def _raqam(eski_yozuv: str, narx: int) -> str:
    n = narx // 100
    if re.fullmatch(r"\d{2,3}", eski_yozuv):
        return str(n // 1000)
    ajr = re.search(r"\D", eski_yozuv)[0]
    return f"{n:,}".replace(",", ajr)


def yangi_matn(matn: str, N: list[dict], almash: dict) -> tuple[str, list[dict]]:
    """Matnda faqat narx raqamlari almashadi. almash: {tartib: yangi narx}. HTML matnga ham, oddiy matnga ham ishlaydi."""
    farq, joylar = [], []
    kerak = {}
    for t, n in almash.items():
        kerak.setdefault((N[t]["qator"], N[t]["narx"]), []).append((t, n))
    out = []
    for q in matn.split("\n"):
        toza = oddiy(q).strip()
        for (qator, eski), L in kerak.items():
            if toza[:300] == qator[:300]:
                for mm in list(_SUM.finditer(q)):
                    if _son(mm[0]) * 100 == eski and L:
                        t, n = L[0]
                        q2 = q[:mm.start()] + _raqam(mm[0], n) + q[mm.end():]
                        farq.append({"kalit": N[t]["kalit"], "eski": eski, "yangi": n})
                        joylar.append(t)
                        q = q2
                        L.pop(0)
                        break
        out.append(q)
    if len(joylar) != len(almash):
        raise MoliyaError("post_matni_mos_emas")
    return "\n".join(out), farq


def eskirgan(m: Moliya, almashma: dict = None) -> list[dict]:
    """Narxi katalogdan farq qiladigan faol postlar. almashma: {(kalit, fan): narx} — hali tasdiqlanmagan narx bilan oldindan ko‘rish."""
    J = _joriy(m)
    for k, n in (almashma or {}).items():
        J[k] = (n, n)
    kan = {r["username"]: r for r in m.con.execute("SELECT * FROM narx_kanal")}
    arxiv = {(r[0], r[1]) for r in m.con.execute("SELECT kalit,fan_id FROM narx_mahsulot GROUP BY kalit,fan_id HAVING SUM(holat='faol')=0")}
    out = []
    for p in m.con.execute("SELECT * FROM narx_post WHERE holat='faol' ORDER BY sana DESC, xabar DESC"):
        N = [dict(r) for r in m.con.execute("SELECT * FROM narx_post_narx WHERE post_id=? ORDER BY tartib", (p["id"],))]
        alm, sotilmaydi = {}, []
        for x in N:
            c = _katalogda(J, x["kalit"], x["fan_id"])
            if c is None and almashma is None and (x["kalit"], x["fan_id"]) in arxiv:
                sotilmaydi.append(x)
            if c and x["narx"] not in c and (almashma is None or (x["kalit"], x["fan_id"]) in almashma or (x["kalit"], None) in almashma or x["fan_id"] is None and any(k == x["kalit"] for k, _ in almashma)):
                alm[x["tartib"]] = c[0]
        k = kan[p["kanal"]]
        if sotilmaydi and not alm:
            out.append({"post_id": p["id"], "kanal": k["nomi"], "username": p["kanal"], "xabar": p["xabar"], "havola": f"https://t.me/{p['kanal']}/{p['xabar']}", "sana": p["sana"], "bosh": p["matn"].split("\n")[0][:90], "farq": [{"kalit": x["kalit"], "eski": x["narx"], "yangi": None} for x in sotilmaydi], "eski_matn": p["matn"], "yangi_matn": p["matn"],
                        "usul": "qolda", "sabab": "Bu mahsulot endi bunday sotilmaydi: postni yangilash yoki o‘chirish kerak", "almash": {}, "qadalgan": k["qadalgan"] == p["xabar"]})
        if not alm:
            continue
        sabab = "Kanalning veb-ko‘rinishi yopiq: bot postning hozirgi matnini o‘qib tekshira olmaydi" if p["kanal"] == "uzzehnms" or k["xato"] == YOPIQ else "Bot bu kanalda tahrirlay olmaydi" if not k["tahrir"] else "Postda maxsus emoji bor, bot uni qayta qo‘ya olmaydi" if p["emoji"] else "Chegirma juftligi: eski va yangi narxni birga o‘ylab yozish kerak" if any(N[t]["eski"] for t in alm) else "Postda fan aytilmagan" if any(N[t]["fan_id"] is None and N[t]["kalit"] not in ("bot_premium_birinchi_oy", "bot_premium_2fan") for t in alm) else None
        try:
            yangi, farq = yangi_matn(p["matn"], N, alm)
        except MoliyaError:
            yangi, farq, sabab = p["matn"], [{"kalit": N[t]["kalit"], "eski": N[t]["narx"], "yangi": n} for t, n in alm.items()], "Matn tuzilishi boshqacha, qo‘lda almashtiriladi"
        out.append({"post_id": p["id"], "kanal": k["nomi"], "username": p["kanal"], "xabar": p["xabar"], "havola": f"https://t.me/{p['kanal']}/{p['xabar']}", "sana": p["sana"], "bosh": p["matn"].split("\n")[0][:90], "farq": farq, "eski_matn": p["matn"], "yangi_matn": yangi,
                    "usul": "qolda" if sabab else "bot", "sabab": sabab, "almash": alm, "qadalgan": k["qadalgan"] == p["xabar"]})
    return out


def tasir(m: Moliya, guruh: dict) -> list[dict]:
    return [{k: x[k] for k in ("post_id", "kanal", "havola", "sana", "bosh", "farq", "usul", "sabab")} for x in eskirgan(m, guruh)]


def qadalgan_tugagan(m: Moliya) -> list[dict]:
    return [dict(r) for r in m.con.execute("SELECT k.nomi kanal, p.sana, p.id post_id, 'https://t.me/'||p.kanal||'/'||p.xabar havola, substr(p.matn,1,60) bosh FROM narx_kanal k JOIN narx_post p ON p.kanal=k.username AND p.xabar=k.qadalgan WHERE p.holat='tugagan'")]


def kuzatuvlar(m: Moliya) -> list[dict]:
    """Solishtirish jadvali uchun: har kanalda har mahsulotning eng oxirgi faol narxi, farq qilsa — o‘sha post. Tugagan aksiyalar alohida belgilanadi."""
    J, kor, out = _joriy(m), {}, []
    for r in m.con.execute("""SELECT n.*, p.kanal, p.xabar, p.sana, p.holat, k.nomi FROM narx_post_narx n JOIN narx_post p ON p.id=n.post_id JOIN narx_kanal k ON k.username=p.kanal WHERE p.holat IN ('faol','tugagan') ORDER BY p.holat, p.sana DESC, p.xabar DESC"""):
        c, k = _katalogda(J, r["kalit"], r["fan_id"]), (r["kanal"], r["kalit"], r["fan_id"], r["holat"])
        yomon = r["holat"] == "faol" and c and r["narx"] not in c
        if k in kor and (not yomon or kor[k]["yomon"]):
            continue
        x = {"kalit": r["kalit"], "fan_id": r["fan_id"], "platforma": "Telegram kanali", "joy": r["nomi"] + (" · tugagan aksiya" if r["holat"] == "tugagan" else ""), "narx": r["narx"], "eski_narx": r["eski"], "sana": r["sana"], "havola": f"https://t.me/{r['kanal']}/{r['xabar']}", "faol": int(r["holat"] == "faol"), "izoh": None, "yomon": yomon}
        kor[k] = x
    return list(kor.values())


# ───────────────────────── Tahrir: taklif → egasi tasdig‘i → bot ─────────────────────────
def tahrir_takliflari(m: Moliya) -> list[dict]:
    """Eskirgan postlar bo‘yicha takliflarni yangilaydi: keraksizi yopiladi, yangisi qo‘shiladi. Hech narsa yuborilmaydi."""
    L = {x["post_id"]: x for x in eskirgan(m)}
    with m.tx():
        for t in m.con.execute("SELECT * FROM narx_post_tahrir WHERE holat IN ('taklif','xato')").fetchall():
            x = L.get(t["post_id"])
            if x is None or x["yangi_matn"] != t["yangi"] or x["eski_matn"] != t["eski"]:
                m.con.execute("UPDATE narx_post_tahrir SET holat='eskirdi',vaqt=? WHERE id=?", (_now(), t["id"]))
            else:
                L.pop(t["post_id"])
        for x in L.values():
            if m.con.execute("SELECT 1 FROM narx_post_tahrir WHERE post_id=? AND holat='tasdiqlandi'", (x["post_id"],)).fetchone():
                continue
            m.con.execute("INSERT INTO narx_post_tahrir(post_id,eski,yangi,farq,usul,sabab,holat,vaqt) VALUES (?,?,?,?,?,?,'taklif',?)", (x["post_id"], x["eski_matn"], x["yangi_matn"], json.dumps(x["farq"]), x["usul"], x["sabab"], _now()))
    return royxat(m)


def royxat(m: Moliya) -> list[dict]:
    return [{**dict(r), "farq": json.loads(r["farq"]), "havola": f"https://t.me/{r['kanal']}/{r['xabar']}"} for r in m.con.execute(
        """SELECT t.id,t.post_id,t.eski,t.yangi,t.farq,t.usul,t.sabab,t.holat,t.natija,t.vaqt,p.kanal,p.xabar,p.sana,k.nomi kanal_nomi FROM narx_post_tahrir t JOIN narx_post p ON p.id=t.post_id JOIN narx_kanal k ON k.username=p.kanal
           WHERE t.holat<>'eskirdi' ORDER BY t.holat='bajarildi', t.id DESC LIMIT 200""")]


def qaror(m: Moliya, ids: list[int], amal: str) -> dict:
    from .narx import tasdiqlovchimi
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    n = 0
    for i in ids:
        if amal == "bekor":                                       # navbatdagi, hali kanalga chiqmagan tahrir qaytarib olinadi
            if m.con.execute("UPDATE narx_post_tahrir SET holat='taklif',kim=NULL,vaqt=? WHERE id=? AND holat='tasdiqlandi'", (_now(), i)).rowcount != 1:
                raise MoliyaError("yozuv_topilmadi")
            n += 1
            continue
        t = m.con.execute("SELECT * FROM narx_post_tahrir WHERE id=? AND holat IN ('taklif','xato')", (i,)).fetchone()
        if not t or (amal == "tasdiqla" and t["usul"] != "bot"):
            raise MoliyaError("yozuv_topilmadi")
        if amal == "tarixiy":                                    # egasi: bu post eski e’lon, tegilmasin
            m.con.execute("UPDATE narx_post SET holat='tarixiy',qolda=1 WHERE id=?", (t["post_id"],))
        m.con.execute("UPDATE narx_post_tahrir SET holat=?,kim=?,vaqt=?,urinish=0,natija=NULL WHERE id=?", ("tasdiqlandi" if amal == "tasdiqla" else "eskirdi", m.actor, _now(), i))
        n += 1
    m.audit("post_tahriri_" + amal, "narx_post_tahrir", None, soni=n, idlar=ids)
    return {"soni": n}


def qolda_bajarildi(m: Moliya, i: int) -> dict:
    """Odam postni o‘zi tahrirladi. Keyingi kanal o‘qishda matn yangilanmagan bo‘lsa, vazifa qaytib chiqadi."""
    t = m.con.execute("SELECT * FROM narx_post_tahrir WHERE id=? AND holat='taklif'", (i,)).fetchone()
    if not t:
        raise MoliyaError("yozuv_topilmadi")
    m.con.execute("UPDATE narx_post_tahrir SET holat='bajarildi',kim=?,vaqt=?,natija='Qo‘lda almashtirildi' WHERE id=?", (m.actor, _now(), i))
    _matn_almashdi(m, t["post_id"], t["yangi"])
    m.audit("post_qolda_almashtirildi", "narx_post_tahrir", i)
    return {"id": i}


def _matn_almashdi(m, post_id, matn, html=None):
    p = m.con.execute("SELECT * FROM narx_post WHERE id=?", (post_id,)).fetchone()
    _yoz(m, {"kanal": p["kanal"], "xabar": p["xabar"], "sana": p["sana"], "matn": matn, "html": html, "media": p["media"], "tugmalar": json.loads(p["tugmalar"] or "[]"), "emoji": p["emoji"]})


def yoqilgan() -> bool:
    return os.environ.get("NARX_POST_TAHRIR") == "1"


async def bajar(m: Moliya, tahrirla, limit=5) -> int:
    """tahrirla(kanal, xabar, html, media, tugmalar) — bot adapteri. Oldin postning hozirgi ko‘rinishi qayta o‘qiladi: orada odam o‘zgartirgan bo‘lsa, ustidan yozilmaydi."""
    if not yoqilgan():
        return 0
    n = 0
    for t in m.con.execute("SELECT t.*,p.kanal,p.xabar,p.media FROM narx_post_tahrir t JOIN narx_post p ON p.id=t.post_id WHERE t.holat='tasdiqlandi' AND t.urinish<3 ORDER BY t.id LIMIT ?", (limit,)).fetchall():
        xato = None
        try:
            hozir = next((p for p in sahifa_oqi(_yukla(t["kanal"], t["xabar"] + 1)) if p["xabar"] == t["xabar"]), None)
            if not hozir:
                xato = "Post kanalda topilmadi"
            elif hozir["emoji"]:
                xato = "Postda maxsus emoji bor, qo‘lda almashtiring"
            elif hozir["matn"] != t["eski"]:
                xato = "Post matni o‘zgargan, taklif qayta tuziladi"
            else:
                N = [dict(r) for r in m.con.execute("SELECT * FROM narx_post_narx WHERE post_id=? ORDER BY tartib", (t["post_id"],))]
                F = json.loads(t["farq"])
                alm = {}
                for f in F:
                    i = next(x["tartib"] for x in N if x["kalit"] == f["kalit"] and x["narx"] == f["eski"] and x["tartib"] not in alm)
                    alm[i] = f["yangi"]
                yangi, _ = yangi_matn(hozir["html"], N, alm)
                if oddiy(yangi) != t["yangi"]:
                    xato = "Yangi matn kutilganidan boshqacha chiqdi"
                else:
                    await tahrirla(t["kanal"], t["xabar"], yangi, hozir["media"], hozir["tugmalar"])
        except Exception as e:  # noqa: BLE001
            log.exception("post tahrirlanmadi %s/%s", t["kanal"], t["xabar"])
            xato = "Telegram rad etdi: " + str(e)[:120]
        with m.tx():
            if xato:
                m.con.execute("UPDATE narx_post_tahrir SET urinish=urinish+1,natija=?,vaqt=?,holat=CASE WHEN urinish>=2 OR ? THEN 'xato' ELSE holat END WHERE id=?", (xato, _now(), not xato.startswith("Telegram"), t["id"]))
            else:
                m.con.execute("UPDATE narx_post_tahrir SET holat='bajarildi',natija='Bot tahrirladi',vaqt=? WHERE id=?", (_now(), t["id"]))
                _matn_almashdi(m, t["post_id"], t["yangi"], yangi)
                n += 1
            m.audit("post_tahrirlandi" if not xato else "post_tahrirlanmadi", "narx_post_tahrir", t["id"], xato=xato)
    return n


# ───────────────────────── Yangi e’lon ─────────────────────────
_USTOZ = {5: ("Rufat Karimov", "16 yillik tajriba"), 4: ("Akram Ruziyev", None), 9: ("Furqat Yovqochev", "8 yillik tajriba")}
_HASHTAG = {5: "Tarix", 4: "Fizika", 9: "Geografiya", 8: "Ona tili", 1: "Matematika", 7: "Biologiya"}


def _s(t):
    return f"{t // 100:,}".replace(",", " ")


def elon(m: Moliya, mahsulot_id: int) -> dict:
    """Narxi katalogdan olingan tayyor e’lon matni. Narx o‘zgarsa, matn qayta so‘ralganda yangi narx bilan chiqadi."""
    from . import narx as X
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=? AND holat='faol'", (mahsulot_id,)).fetchone()
    if not p:
        raise MoliyaError("mahsulot_topilmadi")
    n, odd, ak, v = X.samarali(m, p)
    if not v:
        raise MoliyaError("narx_belgilanmagan")
    fan, ustoz = _HASHTAG.get(p["fan_id"], "Milliy sertifikat"), _USTOZ.get(p["fan_id"])
    narx = (f"💰 <s>{_s(odd)}</s> {_s(n)} so‘m" if ak else f"💰 {_s(n)} so‘m")
    muddat = f"\n⏳ Chegirma {int(ak['oxiri'][8:10])}-{list(_OY)[int(ak['oxiri'][5:7]) - 1]}, soat {ak['oxiri'][11:16]} gacha" if ak and ak["oxiri"] else ""
    k = p["kalit"]
    soni = m.con.execute("SELECT COUNT(*) FROM narx_mahsulot WHERE kalit='kitob' AND fan_id IS ? AND holat='faol'", (p["fan_id"],)).fetchone()[0]
    if k in ("kurs_oy", "kurs_2oy", "kurs_intensiv"):
        bosh = {"kurs_oy": f"🎓 <b>{fan}: oylik kurs</b>", "kurs_2oy": f"🎓 <b>{fan}: 2 oylik kurs</b>", "kurs_intensiv": f"🔥 <b>{fan}: intensiv kurs</b>"}[k]
        tana = (f"👨‍🏫 Ustoz: {ustoz[0]}" + (f", {ustoz[1]}" if ustoz[1] else "") + "\n" if ustoz else "") + "🎥 Yopiq guruhda jonli darslar\n📝 Har darsdan keyin botda uyga vazifa"
        birlik, oxir = {"kurs_oy": " / oy", "kurs_2oy": " / 2 oy"}.get(k, ""), "👉 Yozilish: @uzzehn_bot"
    elif k.startswith("bot_premium"):
        bosh, tana, birlik, oxir = f"💎 <b>Bot Premium{': 2 fan' if k.endswith('2fan') else ''}</b>", "• testlar cheksiz\n• har bir xatoga izoh\n• mocklarning to‘liq tahlili", " / birinchi oy" if "birinchi" in k else " / oy", "👉 Ochish: @uzzehn_bot"
    else:
        bosh = f"📘 <b>{fan}: premium qo‘llanmalar</b>" if k == "kitob" else f"📦 <b>{p['nomi']}</b>"
        tana, birlik, oxir = (f"{soni} ta kitobdan istalganini tanlaysiz" if k == "kitob" else p["tavsif"] or "Elektron PDF") + "\n📱 To‘lovdan keyin PDF Telegram’ga keladi", " / har bir kitob" if k == "kitob" else "", "👉 Namuna va buyurtma: @uzzehn_bot"
    h = f"{bosh}\n\n{tana}\n\n{narx}{birlik}{muddat}\n\n{oxir}"
    return {"html": h, "matn": oddiy(h), "narx": n, "mahsulot": p["nomi"], "tekshiruv": [x for x in narxlar_top(oddiy(h), p["fan_id"])]}
