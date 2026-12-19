"""Kodni o'zgartiradi. Ishlatish: python patch_1213.py <ildiz> (masalan /root/uzzehn)."""
import sys, re, shutil, os
R = sys.argv[1]
def rd(p): return open(os.path.join(R, p), "rb").read().decode("utf-8")
def wr(p, s): open(os.path.join(R, p), "wb").write(s.encode("utf-8"))
def must(s, a, nom):
    if a not in s: raise SystemExit(f"TOPILMADI: {nom}")

# 1) yangi modullar
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tezkor3.py"), os.path.join(R, "bot/handlers/umumiy/tezkor3.py"))
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "challenge30.py"), os.path.join(R, "bot/handlers/umumiy/challenge30.py"))

# 2) common.py: reklama fani bo'lmasa — tezkor 3 savol
p = "bot/handlers/umumiy/common.py"; s = rd(p)
nl = "\r\n" if "\r\n" in s else "\n"
a = "        await message.answer(_salom + WELCOME_TEXT, reply_markup=await fan_tugmalari(session))"
must(s, a, "common WELCOME")
if "tezkor3" not in s:
    ins = ("        if not _rk:  # 12.12.2026: fan so'rashdan oldin tezkor 3 savol" + nl +
           "            from bot.handlers.umumiy import tezkor3 as _tz3" + nl +
           "            await state.set_state(Onboarding.fan)" + nl +
           "            await _tz3.boshla(message, state)" + nl +
           "            return" + nl)
    s = s.replace(a, ins + a, 1)
wr(p, s)

# 3) middleware o'tkazmasi
p = "bot/handlers/oquv/fan_tanlash.py"; s = rd(p)
a = '"ql:", "qla:")   # qo\'llanma do\'koni'
must(s, a, "OTKAZILADIGAN_CB")
if '"tz3:"' not in s:
    s = s.replace(a, '"ql:", "qla:",   # qo\'llanma do\'koni\n                    "tz3:", "ch30:")   # 12.12.2026: tezkor 3 savol, challenge'.replace("\n", "\r\n" if "\r\n" in s else "\n"), 1)
a = 'OTKAZILADIGAN_BUYRUQ = ("/start", "/bekor", "/cancel", "/subject", "/help")'
must(s, a, "OTKAZILADIGAN_BUYRUQ")
s = s.replace(a, 'OTKAZILADIGAN_BUYRUQ = ("/start", "/bekor", "/cancel", "/subject", "/help", "/challenge")', 1)
wr(p, s)

# 4) main.py: routerlar common'dan oldin
p = "bot/main.py"; s = rd(p)
a = "    dp.include_router(_archa_havola.router)"
must(s, a, "main archa")
if "challenge30" not in s:
    s = s.replace(a, a + "\n    # 12.12.2026: 30 kunlik challenge (?start=a30, /challenge) va tezkor 3 savol\n"
                  "    from bot.handlers.umumiy import challenge30 as _ch30, tezkor3 as _tz3\n"
                  "    dp.include_router(_ch30.router)\n    dp.include_router(_tz3.router)", 1)
wr(p, s)

# 5) kunlik eslatma 20:00 ga (eng faol soat)
p = "bot/services/umumiy/notifier.py"; s = rd(p)
a = "DAILY_HOUR = 18         # mahalliy vaqt"
must(s, a, "DAILY_HOUR")
s = s.replace(a, "DAILY_HOUR = 20         # mahalliy vaqt (12.12.2026: 18 → 20, botning eng faol soati)", 1)
wr(p, s)
print("PATCH OK", R)
