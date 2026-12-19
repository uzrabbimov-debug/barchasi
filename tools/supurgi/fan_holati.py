# -*- coding: utf-8 -*-
"""Fan tayyorligi — video admin ekranida nima ko'rinishini oldindan aytadi.

Nega kerak. Video admin «🎬 Video joylash» ni bosdi va bo'sh ro'yxat
ko'rdi: «To'liq yopilgan: 0/0 mavzu» (skrinshot, 03.09.2026). Bazada
mavzu bor-yo'qligini ekranga qarab bilib bo'lmaydi — sabab bir necha
xil bo'lishi mumkin:

  • fan `is_active = 0` — o'quvchiga umuman ko'rinmaydi;
  • mavzularga bo'lim raqami yozilmagan (`section_no = 0`) — panel
    aynan shu raqam bo'yicha guruhlaydi, nol bo'lsa ro'yxat bo'sh;
  • mavzular bor, qism-mavzu yoki usul turi yo'q — video yuklash
    yo'li oxirigacha bormaydi;
  • savol yo'q — o'quvchi mavzuni ochsa, devorga uriladi.

Bu vosita hammasini bitta jadvalda ko'rsatadi. Hech narsa
o'zgartirmaydi.

Ishlatish:
    python -m tools.supurgi.fan_holati
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

# `tools/supurgi/` ichida turadi — ildiz IKKI qavat yuqorida.
ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main() -> int:
    if not BAZA.exists():
        print("Baza topilmadi:", BAZA)
        return 1
    c = sqlite3.connect(BAZA)
    c.row_factory = sqlite3.Row

    fanlar = c.execute(
        'SELECT id, name_uz_lat, is_active FROM subjects ORDER BY "order"'
    ).fetchall()

    print("═" * 72)
    print("FAN TAYYORLIGI")
    print("═" * 72)
    print(f"{'Fan':<26}{'faol':>5}{'mavzu':>7}{'blokli':>8}"
          f"{'blok':>6}{'qism':>6}{'usul':>7}{'savol':>8}{'video':>6}")
    print("─" * 72)

    muammo = []
    for f in fanlar:
        sid = f["id"]
        mavzu = c.execute("SELECT count(*) FROM topics WHERE subject_id=?",
                          (sid,)).fetchone()[0]
        blokli = c.execute(
            "SELECT count(*) FROM topics WHERE subject_id=? AND section_no>0",
            (sid,)).fetchone()[0]
        blok = c.execute(
            "SELECT count(DISTINCT section_no) FROM topics "
            "WHERE subject_id=? AND section_no>0", (sid,)).fetchone()[0]
        qism = c.execute(
            "SELECT count(*) FROM subtopics s JOIN topics t ON t.id=s.topic_id "
            "WHERE t.subject_id=?", (sid,)).fetchone()[0]
        usul = c.execute(
            "SELECT count(*) FROM method_types m JOIN topics t ON t.id=m.topic_id "
            "WHERE t.subject_id=?", (sid,)).fetchone()[0]
        savol = c.execute(
            "SELECT count(*) FROM tests te JOIN topics t ON t.id=te.topic_id "
            "WHERE t.subject_id=? AND te.is_published=1", (sid,)).fetchone()[0]
        video = c.execute(
            "SELECT count(*) FROM lessons l JOIN topics t ON t.id=l.topic_id "
            "WHERE t.subject_id=? AND l.is_published=1", (sid,)).fetchone()[0]

        print(f"{f['name_uz_lat'][:25]:<26}{'ha' if f['is_active'] else 'yo`q':>5}"
              f"{mavzu:>7}{blokli:>8}{blok:>6}{qism:>6}{usul:>7}"
              f"{savol:>8}{video:>6}")

        if mavzu and not blokli:
            muammo.append(
                f"{f['name_uz_lat']}: {mavzu} ta mavzu bor, lekin BIRORTASIGA "
                f"bo'lim raqami yozilmagan → video panelida ro'yxat BO'SH "
                f"chiqadi.")
        if blokli and not qism:
            muammo.append(
                f"{f['name_uz_lat']}: qism-mavzular yo'q → video yuklash "
                f"yo'li mavzudan nariga o'tmaydi.")
        if qism and not usul:
            muammo.append(
                f"{f['name_uz_lat']}: usul turlari yo'q → qisqa video "
                f"yuklab bo'lmaydi.")
        if f["is_active"] and not savol:
            muammo.append(
                f"{f['name_uz_lat']}: fan YOQILGAN, lekin savol yo'q → "
                f"o'quvchi bo'sh ekranga uriladi.")

    print("─" * 72)
    print("blokli = bo'lim raqami yozilgan mavzular "
          "(video paneli faqat shularni ko'rsatadi)")

    if muammo:
        print("\n⚠️ TOPILGAN MUAMMOLAR")
        for m in muammo:
            print(f"  • {m}")
    else:
        print("\n✅ Fanlar tuzilishida muammo topilmadi.")

    c.close()
    return 1 if muammo else 0


if __name__ == "__main__":
    sys.exit(main())
