"""Tugma <-> handler auditi: har bir tugma (callback_data / reply text) handlerga ulanganmi?

'O'lik tugma' (bossang hech narsa bo'lmaydigan) va ulanmagan handler'larni topadi.
Statik tahlil — regex bilan, tarmoqsiz.
"""
import re
import glob
import os

FILES = glob.glob("bot/handlers/*.py") + ["bot/keyboards.py"]

cb_buttons = []     # (file, static_prefix, is_dynamic, raw)
text_buttons = set()  # reply KeyboardButton matnlari (statik)
cb_handlers_exact = set()
cb_handlers_prefix = set()
text_handlers = set()
text_handlers_dynamic = False
commands = set()

cb_btn_re = re.compile(r"""callback_data\s*=\s*(f?)(['"])(.*?)\2""", re.S)
kbtn_re = re.compile(r"""(?<![A-Za-z])KeyboardButton\(\s*text\s*=\s*(f?)(['"])(.*?)\2""", re.S)
eq_re = re.compile(r"""F\.data\s*==\s*(['"])(.*?)\1""")
sw_re = re.compile(r"""F\.data\.startswith\(\s*(['"])(.*?)\1""")
sw_tuple_re = re.compile(r"""F\.data\.startswith\(\s*\((.*?)\)""", re.S)
in_re = re.compile(r"""F\.data\.in_\(\s*[\[\{](.*?)[\]\}]""", re.S)
text_eq_re = re.compile(r"""F\.text\s*==\s*(['"])(.*?)\1""")
text_in_re = re.compile(r"""F\.text\.in_\(\s*[\[\{](.*?)[\]\}]""", re.S)
cmd_re = re.compile(r"""Command\(\s*(['"])(.*?)\1""")
str_in_re = re.compile(r"""(['"])(.*?)\1""")


def static_prefix(s):
    i = s.find("{")
    return (s[:i], True) if i >= 0 else (s, False)


for path in FILES:
    with open(path, encoding="utf-8") as f:
        src = f.read()
    for m in cb_btn_re.finditer(src):
        sp, dyn = static_prefix(m.group(3))
        cb_buttons.append((os.path.basename(path), sp, dyn, m.group(3)))
    for m in kbtn_re.finditer(src):
        if "{" not in m.group(3):
            text_buttons.add(m.group(3))
    for m in eq_re.finditer(src):
        cb_handlers_exact.add(m.group(2))
    for m in sw_re.finditer(src):
        cb_handlers_prefix.add(m.group(2))
    for m in sw_tuple_re.finditer(src):
        for sm in str_in_re.finditer(m.group(1)):
            cb_handlers_prefix.add(sm.group(2))
    for m in in_re.finditer(src):
        for sm in str_in_re.finditer(m.group(1)):
            cb_handlers_exact.add(sm.group(2))
    for m in text_eq_re.finditer(src):
        text_handlers.add(m.group(2))
    for m in text_in_re.finditer(src):
        for sm in str_in_re.finditer(m.group(1)):
            text_handlers.add(sm.group(2))
    for m in cmd_re.finditer(src):
        commands.add(m.group(2))


def cb_matched(sp, dyn):
    if not dyn and sp in cb_handlers_exact:
        return True
    for p in cb_handlers_prefix:
        if sp.startswith(p) or (dyn and p.startswith(sp)):
            return True
    return False


print("=== STATISTIKA ===")
print(f"callback tugmalar: {len(cb_buttons)} | exact handler: {len(cb_handlers_exact)} | "
      f"prefix handler: {len(cb_handlers_prefix)}")
print(f"reply-text tugmalar: {len(text_buttons)} | F.text handler: {len(text_handlers)}")
print(f"Command'lar: {sorted(commands)}")

orphan_cb = []
seen = set()
for fname, sp, dyn, raw in cb_buttons:
    key = (sp, dyn)
    if key in seen:
        continue
    seen.add(key)
    if sp in ("",):  # url tugma yoki bo'sh — o'tkazib yuboramiz
        continue
    if not cb_matched(sp, dyn):
        orphan_cb.append((fname, raw))

orphan_text = sorted(t for t in text_buttons if t not in text_handlers)

print("\n=== O'LIK CALLBACK TUGMALAR (handler yo'q) ===")
if orphan_cb:
    for fname, raw in sorted(set(orphan_cb)):
        print(f"  ❌ '{raw}'  ({fname})")
else:
    print("  ✅ Yo'q — har callback tugma handlerga ulangan")

print("\n=== O'LIK REPLY-TEXT TUGMALAR (F.text handler yo'q) ===")
if orphan_text:
    for t in orphan_text:
        print(f"  ❌ '{t}'")
else:
    print("  ✅ Yo'q — har reply tugma handlerga ulangan")
