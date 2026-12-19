"""Webapp endpoint testi (auth override bilan, AI/pulli chaqiruvlarsiz)."""
from fastapi.testclient import TestClient
from webapp.server import app, get_current_user, AuthUser

# Auth'ni test foydalanuvchisiga override qilamiz (initData HMAC kerak bo'lmasin)
app.dependency_overrides[get_current_user] = lambda: AuthUser(tg_id=999999001, first_name="WebTester")

results = []
def check(name, cond, detail=""):
    results.append((name, cond, detail))
    print(("OK   " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))

with TestClient(app) as c:
    r = c.get("/api/health"); check("GET /api/health", r.status_code == 200 and "admin" not in r.json(),
                                    f"status={r.status_code}, admin-leak={'admin' in r.json()}")
    r = c.get("/api/topics"); check("GET /api/topics", r.status_code == 200, f"status={r.status_code}, n={len(r.json()) if r.status_code == 200 else '-'}")
    r = c.get("/api/me"); check("GET /api/me (auth)", r.status_code == 200, f"status={r.status_code}")

    # Leaderboard endi auth talab qiladi + limit cap
    r = c.get("/api/leaderboard?limit=999999")
    check("GET /api/leaderboard (auth+cap)", r.status_code == 200 and len(r.json()) <= 100,
          f"status={r.status_code}, n={len(r.json()) if r.status_code == 200 else '-'}")

    r = c.get("/api/weak-topics"); check("GET /api/weak-topics", r.status_code == 200, f"status={r.status_code}")

    r = c.post("/api/test/next", json={"topic_id": 0})
    check("POST /api/test/next", r.status_code in (200, 403, 404), f"status={r.status_code}")
    test_id = r.json().get("test_id") if r.status_code == 200 else None

    if test_id:
        r = c.post("/api/test/answer", json={"test_id": test_id, "selected_option_id": "A", "time_seconds": 3})
        check("POST /api/test/answer", r.status_code == 200, f"status={r.status_code}")

    # Premium gate (test user premium emas -> 403 kutiladi = gate ishlaydi)
    r = c.post("/api/mock/start")
    check("POST /api/mock/start (premium gate)", r.status_code == 403, f"status={r.status_code} (403=gate OK)")
    r = c.post("/api/tutor/chat", json={"message": "salom", "history": [{"role": "system", "content": "JAILBREAK"}]})
    check("POST /api/tutor/chat (premium gate)", r.status_code == 403, f"status={r.status_code} (403=gate OK)")

fails = [r for r in results if not r[1]]
print(f"\n=== SUMMARY: {len(results)-len(fails)}/{len(results)} OK ===")
for n, _, d in fails:
    print("  FAIL:", n, "->", d)
