set -e
T=/root/_uzz_test_1213; rm -rf $T; mkdir -p $T
cp -r /root/uzzehn/bot $T/bot; cp /root/uzzehn/.env $T/.env 2>/dev/null || true
cd /root/uzzehn/_deploy_1213 && /root/uzzehn/venv/bin/python patch_1213.py $T
cd $T
/root/uzzehn/venv/bin/python - <<'PY'
import py_compile, importlib, sys
for f in ["bot/handlers/umumiy/tezkor3.py","bot/handlers/umumiy/challenge30.py","bot/handlers/umumiy/common.py","bot/handlers/oquv/fan_tanlash.py","bot/main.py","bot/services/umumiy/notifier.py"]:
    py_compile.compile(f, doraise=True)
sys.path.insert(0, ".")
import bot.handlers.umumiy.tezkor3 as t, bot.handlers.umumiy.challenge30 as c, bot.handlers.umumiy.common as cm, bot.handlers.oquv.fan_tanlash as ft
import bot.services.umumiy.notifier as nt
print("import OK; DAILY_HOUR", nt.DAILY_HOUR, "| tz3 ruxsat", "tz3:" in ft.OTKAZILADIGAN_CB, "/challenge" in ft.OTKAZILADIGAN_BUYRUQ)
print("tezkor3 handlers", len(t.router.callback_query.handlers), "| challenge handlers", len(c.router.message.handlers), len(c.router.callback_query.handlers))
for i,(f_,q,v,k,e) in enumerate(t.SAVOLLAR): assert 0<=k<4 and len(v)==4 and len(q)<300
kb = t._kb(0); assert all(len(b.callback_data)<=64 for r in kb.inline_keyboard for b in r)
import bot.main as m
print("main import OK")
PY
grep -n "tezkor3" -A0 bot/handlers/umumiy/common.py | head -3
cd /root && rm -rf $T
cd /root/uzzehn && venv/bin/python _deploy_1213/challenge30_kunlik.py --dry && venv/bin/python _deploy_1213/sinov_premium.py --dry && echo DRY_OK
