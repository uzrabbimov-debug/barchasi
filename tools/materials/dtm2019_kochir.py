# -*- coding: utf-8 -*-
"""DTM 2019 savollarini alohida bazaga yozish yordamchisi.

Savollar bet RASMIDAN o'qib ko'chiriladi (matn qatlami yo'q), shuning
uchun ko'chirish qo'lda bo'ladi. Bu modul yozishni bir xil qoidaga
soladi va javobni KALIT bilan solishtiradi.

Yozuv standarti (loyiha qoidalari):
  * `$v_{0}$`, `$t^{2}$` -- indeks va daraja math ichida;
  * `m/s$^{2}$`, `45$^{\\circ}$` -- birlik va gradus;
  * `$\\cdot$` ko'paytirish, `$\\sqrt{...}$` ildiz;
  * chizma kerak bo'lsa -- `shakl` maydoniga TikZ kodi.

    from dtm2019_kochir import Ko'chiruvchi
    k = Kochiruvchi("Dinamika. Statika")
    k.qosh(1, bet=19, matn="...", a="...", b="...", c="...", d="...",
           yechim=["1-qadam ...", "2-qadam ..."], usul=2242)
    k.saqla()
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fizika_dtm2019.db"


class Kochiruvchi:
    def __init__(self, bolim: str):
        self.db = sqlite3.connect(BAZA)
        self.db.row_factory = sqlite3.Row
        r = self.db.execute("SELECT id FROM bolimlar WHERE nom = ?",
                            (bolim,)).fetchone()
        if not r:
            raise SystemExit(f"bo'lim topilmadi: {bolim}")
        self.bolim_id = r["id"]
        self.bolim = bolim
        self.qoshilgan = 0
        self.nomos = []

    def kalit(self, raqam: int) -> str | None:
        r = self.db.execute(
            "SELECT javob FROM kalitlar WHERE bolim_id = ? AND raqam = ?",
            (self.bolim_id, raqam)).fetchone()
        return r["javob"] if r else None

    def qosh(self, raqam, bet, matn, a, b, c, d, yechim,
             usul=None, shakl=None, javob=None):
        """Bitta savolni qo'shadi.

        `javob` berilsa -- KALIT bilan solishtiriladi. Nomuvofiqlik
        o'chirilmaydi, hisobotda ko'rsatiladi: bu yo ko'chirishda
        xato, yo kitobdagi kalit xatosi -- ikkalasi ham odam
        qaroriga muhtoj.
        """
        k = self.kalit(raqam)
        if javob and k and javob != k:
            self.nomos.append((raqam, javob, k))
        self.db.execute(
            "INSERT OR REPLACE INTO savollar (bolim_id, raqam, bet, matn, "
            "variant_a, variant_b, variant_c, variant_d, kalit, yechim, "
            "shakl, method_type_id, holat) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'xom')",
            (self.bolim_id, raqam, bet, matn.strip(), a, b, c, d,
             javob or k, "\n".join(yechim) if yechim else None,
             shakl, usul))
        self.qoshilgan += 1

    def saqla(self):
        self.db.commit()
        print(f"{self.bolim}: {self.qoshilgan} ta savol yozildi")
        if self.nomos:
            print(f"  KALIT bilan nomuvofiq: {len(self.nomos)}")
            for raqam, meniki, kitob in self.nomos:
                print(f"    {raqam}-savol: yechim {meniki}, kalit {kitob}")
        else:
            print("  javoblar kalit bilan to'liq mos")
