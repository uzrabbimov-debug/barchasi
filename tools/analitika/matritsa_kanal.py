# -*- coding: utf-8 -*-
"""Kanal uchun matritsa hisoboti — har fan, kunlik va haftalik, har o'quvchi.

`/matritsa` buyrug'i bitta ekranda 60 kunlik UMUMIY usul kesimini
beradi: kim ishlagani ko'rinmaydi, kun/hafta bo'linmaydi. Kanalga esa
«bugun va shu hafta kim qancha ishladi, qayerda yiqildi» kerak.

Mantiq `bot/services/oquv/matritsa.py` bilan bir xil:
  * fan — urinishning O'Z mavzusi orqali (`test_attempts.topic_id`);
  * usul — `tests.method_type_id`;
  * zaif — 60% dan past, belgi 🔴 <40 · 🟡 <60 · 🟢;
  * ishonchli foiz uchun kamida 3 urinish.

Vaqt TOSHKENT bo'yicha (UTC+5): bazada `attempted_at` UTC. «Kunlik» —
Toshkent vaqti bilan bugungi kun, «haftalik» — bugun bilan birga 7 kun.

Xodimlar (admin, mutaxassis, sotuv, video) CHIQARILADI — kanal
o'quvchilar haqida.

Faqat O'QIYDI. Jonli bazaga emas, uning nusxasiga qarab ishlatiladi:

    python tools/analitika/matritsa_kanal.py --baza E:/soxb/_tmp/server/matritsa_nusxa.db
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from html import escape
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
TOSHKENT = timedelta(hours=5)
MIN_URINISH = 3
ZAIF = 60.0


def h(matn: str) -> str:
    """HTML xavfsiz, lekin tutuqsiz: «to&#x27;p» emas, «to'p»."""
    return escape(matn or "", quote=False)


def belgi(foiz: float) -> str:
    return "🔴" if foiz < 40 else ("🟡" if foiz < ZAIF else "🟢")


@dataclass
class Oquvchi:
    nik: str
    urinish: int = 0
    togri: int = 0
    mavzular: dict = field(default_factory=dict)   # nom -> [urinish, togri]

    @property
    def foiz(self) -> float:
        return 100 * self.togri / self.urinish if self.urinish else 0.0

    def eng_zaif(self) -> str:
        nomzod = [(100 * t / n, n, nom) for nom, (n, t) in self.mavzular.items()
                  if n >= MIN_URINISH]
        if not nomzod:
            return ""
        foiz, n, nom = min(nomzod)
        return f"{nom} {foiz:.0f}%" if foiz < ZAIF else ""


def nik(tg_username, first_name, uid) -> str:
    """@username, bo'lmasa ism. Ismda harf yo'q bo'lsa («-», «...») —
    kanalda ma'nosiz qator chiqmasin, ichki raqam bilan ko'rsatiladi."""
    if tg_username:
        return "@" + tg_username
    if first_name and any(c.isalnum() for c in first_name):
        return first_name.strip()
    return f"o'quvchi #{uid}"


def xodim_idlari(db) -> set:
    idlar = {r[0] for r in db.execute(
        "SELECT id FROM users WHERE role IN ('admin', 'video')")}
    idlar |= {r[0] for r in db.execute(
        "SELECT user_id FROM staff_roles WHERE is_active = 1 AND user_id IS NOT NULL")}
    return idlar


def davr_boshi(hozir_utc: datetime, kun: int) -> datetime:
    """Toshkent yarim tuni (kun-1 kun oldin) — UTC da."""
    tosh = hozir_utc + TOSHKENT
    boshi = tosh.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=kun - 1)
    return boshi - TOSHKENT


def davr(db, fan_id: int, boshi: datetime, xodim: set) -> tuple[list, list]:
    """(o'quvchilar, usul kesimi) — bitta fan, bitta davr."""
    rows = db.execute("""
        SELECT u.id, u.tg_username, u.first_name, u.tg_user_id,
               COALESCE(tp.name_uz_lat, '—'), COALESCE(ta.is_correct, 0)
          FROM test_attempts ta
          JOIN users u   ON u.id = ta.user_id
          JOIN topics tp ON tp.id = ta.topic_id
         WHERE tp.subject_id = ? AND ta.attempted_at >= ?
    """, (fan_id, boshi.strftime("%Y-%m-%d %H:%M:%S"))).fetchall()

    oquvchilar: dict[int, Oquvchi] = {}
    for uid, un, fn, tg, mavzu, togri in rows:
        if uid in xodim:
            continue
        o = oquvchilar.setdefault(uid, Oquvchi(nik(un, fn, uid)))
        o.urinish += 1
        o.togri += int(togri)
        m = o.mavzular.setdefault(mavzu, [0, 0])
        m[0] += 1
        m[1] += int(togri)

    usul = db.execute(f"""
        SELECT COALESCE(mt.name, '—'), COALESCE(tp.name_uz_lat, '—'),
               COUNT(*), SUM(COALESCE(ta.is_correct, 0))
          FROM test_attempts ta
          JOIN tests te        ON te.id = ta.test_id
          JOIN method_types mt ON mt.id = te.method_type_id
          JOIN topics tp       ON tp.id = ta.topic_id
         WHERE tp.subject_id = ? AND ta.attempted_at >= ?
           AND ta.user_id NOT IN ({",".join(str(i) for i in xodim) or "0"})
         GROUP BY mt.id
        HAVING COUNT(*) >= ?
    """, (fan_id, boshi.strftime("%Y-%m-%d %H:%M:%S"), MIN_URINISH)).fetchall()
    usul = sorted(((100 * t / n, n, t, nom, mv) for nom, mv, n, t in usul))
    return sorted(oquvchilar.values(), key=lambda o: (-o.urinish, -o.foiz)), usul


def bolim(sarlavha: str, oquvchilar: list, usul: list, eng_kop: int = 25) -> list[str]:
    if not oquvchilar:
        return [f"<b>{sarlavha}</b>", "<i>Bu davrda hech kim test ishlamadi.</i>"]
    jami_n = sum(o.urinish for o in oquvchilar)
    jami_t = sum(o.togri for o in oquvchilar)
    s = [f"<b>{sarlavha}</b>",
         f"👥 {len(oquvchilar)} o'quvchi · 🧪 {jami_n} javob · "
         f"✅ {100 * jami_t / jami_n:.0f}%", ""]
    for i, o in enumerate(oquvchilar[:eng_kop], 1):
        zaif = o.eng_zaif()
        s.append(f"{i}. {h(o.nik)} — {o.urinish} ta · "
                 f"{belgi(o.foiz)} {o.foiz:.0f}%"
                 + (f"\n    ↳ zaif: {h(zaif)}" if zaif else ""))
    if len(oquvchilar) > eng_kop:
        s.append(f"<i>… yana {len(oquvchilar) - eng_kop} o'quvchi</i>")
    zaiflar = [u for u in usul if u[0] < ZAIF][:5]
    if zaiflar:
        s += ["", "📉 <b>Ko'pchilik yiqilgan usullar</b>"]
        for foiz, n, t, nom, mv in zaiflar:
            joy = "" if nom.strip().lower() == mv.strip().lower() else f" · <i>{h(mv)}</i>"
            s.append(f"{belgi(foiz)} {h(nom)}{joy} — {foiz:.0f}% ({t}/{n})")
    return s


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", required=True)
    p.add_argument("--chiqish", default=str(Path("E:/soxb/_tmp/server/matritsa_kanal")))
    a = p.parse_args()

    db = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    hozir = datetime.utcnow()
    xodim = xodim_idlari(db)
    fanlar = db.execute("""
        SELECT DISTINCT s.id, s.name_uz_lat
          FROM test_attempts ta JOIN topics tp ON tp.id = ta.topic_id
          JOIN subjects s ON s.id = tp.subject_id
         WHERE ta.attempted_at >= ? ORDER BY s.id
    """, (davr_boshi(hozir, 7).strftime("%Y-%m-%d %H:%M:%S"),)).fetchall()

    chiq = Path(a.chiqish)
    chiq.mkdir(parents=True, exist_ok=True)
    bugun = (hozir + TOSHKENT).strftime("%d.%m.%Y")
    hafta = (hozir + TOSHKENT - timedelta(days=6)).strftime("%d.%m")

    for fan_id, fan_nomi in fanlar:
        kun_o, kun_u = davr(db, fan_id, davr_boshi(hozir, 1), xodim)
        haf_o, haf_u = davr(db, fan_id, davr_boshi(hozir, 7), xodim)
        matn = [f"📊 <b>{h(fan_nomi.upper())} — XATOLAR MATRITSASI</b>", ""]
        matn += bolim(f"📅 Kunlik · {bugun}", kun_o, kun_u)
        matn += ["", "━━━━━━━━━━━━━━", ""]
        matn += bolim(f"🗓 Haftalik · {hafta}–{bugun}", haf_o, haf_u)
        matn += ["", "<i>🟢 ≥60% · 🟡 40–59% · 🔴 &lt;40% · zaif mavzu kamida "
                 f"{MIN_URINISH} javobdan</i>", "@uzzehn_bot"]
        fayl = chiq / f"{fan_id}_{fan_nomi.split()[0].lower()}.txt"
        fayl.write_text("\n".join(matn), encoding="utf-8")
        uzunlik = len("\n".join(matn))
        ogoh = "  ⚠️ 4096 dan uzun — ikki xabarga bo'ling" if uzunlik > 4096 else ""
        print(f"{uzunlik:5} belgi{ogoh} | {fan_nomi:12} kun: {len(kun_o):3} o'quvchi · hafta: {len(haf_o):3} → {fayl.name}")
    print(f"\nXodim chiqarildi: {len(xodim)} · vaqt: Toshkent {bugun} "
          f"{(hozir + TOSHKENT):%H:%M}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
