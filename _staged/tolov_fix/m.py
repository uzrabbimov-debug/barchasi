import json, urllib.request
env = dict(l.strip().split("=", 1) for l in open("/root/.env") if "=" in l and not l.lstrip().startswith("#"))
key = env["OPENAI_API_KEY"].strip().strip('"')
r = json.load(urllib.request.urlopen(urllib.request.Request("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {key}"}), timeout=30))
print([m["id"] for m in r["data"] if m["id"].startswith(("gpt-5","gpt-4.1","gpt-4o"))])
