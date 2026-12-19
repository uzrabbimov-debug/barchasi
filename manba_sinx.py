"""Kunlik: CBU kursi + (token bo'lsa) Meta xarajati. `--import fayl.json` — tayyor qatorlarni yuklash."""
import json, re, sys, urllib.parse, urllib.request
from datetime import date, timedelta
sys.path.insert(0, "/root/uzzehn")
from bot.services.sotuv import manba_moliya as mm  # noqa: E402

if "--import" in sys.argv:
    q = json.load(open(sys.argv[sys.argv.index("--import") + 1]))
    print("import", mm.xarajat_import(q))
try:
    print("kurs", mm.kurs_yangila())
except Exception as ex:
    print("kurs xato", ex)
ENV = dict(l.strip().split("=", 1) for l in open("/root/uzzehn/.env") if "=" in l and not l.lstrip().startswith("#"))
TOK = ENV.get("META_ADS_TOKEN", "").strip().strip('"')
KAB = [k.strip() for k in ENV.get("META_AD_ACCOUNTS", "act_1296158595238656,act_2177635563109996").strip('"').split(",") if k.strip()]
FAN = [("ona_tili", "onatili"), ("ona tili", "onatili"), ("geografiya", "geografiya"), ("geo", "geografiya"), ("tarix", "tarix"),
       ("fizika", "fizika"), ("biologiya", "biologiya"), ("matematika", "matematika")]
if TOK:
    since, until = (date.today() - timedelta(days=3)).isoformat(), date.today().isoformat()
    jami = []
    for k in KAB:
        url = f"https://graph.facebook.com/v21.0/{k}/insights?" + urllib.parse.urlencode({
            "level": "ad", "time_increment": 1, "limit": 500, "access_token": TOK,
            "fields": "ad_id,ad_name,campaign_name,spend,impressions,clicks,date_start",
            "time_range": json.dumps({"since": since, "until": until})})
        while url:
            r = json.load(urllib.request.urlopen(url, timeout=30))
            for x in r.get("data", []):
                t = f"{x.get('ad_name', '')} {x.get('campaign_name', '')}".lower()
                fan = next((v for kk, v in FAN if kk in t), "umumiy")
                jami.append({"sana": x["date_start"], "kabinet": k, "ad_id": x["ad_id"], "ad_nomi": x.get("ad_name"),
                             "kampaniya": x.get("campaign_name"), "fan": fan, "belgi": "", "spend_usd": float(x.get("spend") or 0),
                             "impressions": int(x.get("impressions") or 0), "clicks": int(x.get("clicks") or 0)})
            url = r.get("paging", {}).get("next")
    print("meta", mm.xarajat_import(jami))
else:
    print("meta: token yo'q, o'tkazildi")
