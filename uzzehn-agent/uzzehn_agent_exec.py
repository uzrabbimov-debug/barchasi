#!/usr/bin/env python3
"""UZZEHN agent — 1-bosqich: xavfsiz ijro moduli.

Pinlangan xabardagi «RUN <n> [t=<sek>]\n<buyruq>» ni bajaradi va natijani «RES <n>» qilib o'sha xabarga yozadi.
Himoya:
  * faqat bot O'ZI yozgan (from.id == BOT_ID) pinlangan xabar qabul qilinadi;
  * /etc/uzzehn-agent/STOP fayli bo'lsa — hech narsa bajarilmaydi;
  * har buyruqqa vaqt chegarasi (standart 240 s), oshsa butun process group o'ldiriladi;
  * har buyruq audit jurnaliga yoziladi (vaqt, raqam, sha256, rc, davomiylik);
  * 'uzagent' foydalanuvchisi nomidan ishlaydi (root emas, sudo yo'q, docker yo'q).
Faqat standart kutubxona.
"""
import hashlib, json, os, re, signal, socket, subprocess, threading, time, urllib.parse, urllib.request

_gai = socket.getaddrinfo
socket.getaddrinfo = lambda h, *a, **k: [r for r in _gai(h, *a, **k) if r[0] == socket.AF_INET] or _gai(h, *a, **k)  # IPv6 sekinligini chetlab

CONF = "/etc/uzzehn-agent/agent.env"
STOP = "/etc/uzzehn-agent/STOP"
STATE = "/var/lib/uzzehn-agent"
LOGD = "/var/log/uzzehn-agent"
ENV = {}
for line in open(CONF, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        ENV[k] = v
TOKEN, CHAT, BOT_ID = ENV["BOT_TOKEN"], ENV["CHAT_ID"], int(ENV["BOT_ID"])
DEFAULT_T, MAX_T = int(ENV.get("DEFAULT_TIMEOUT", "240")), int(ENV.get("MAX_TIMEOUT", "1800"))
LIMIT = 3600
OUTD = os.path.join(STATE, "out")
os.makedirs(OUTD, exist_ok=True)


def api(method, **p):
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{method}", data=urllib.parse.urlencode(p).encode())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def err(msg):  # tokenni hech qachon yozmaymiz: faqat xato turi
    with open(os.path.join(LOGD, "error.log"), "a") as f:
        f.write(f"{time.strftime('%F %T')} {msg}\n")


def audit(**rec):
    rec["ts"] = time.strftime("%F %T")
    with open(os.path.join(LOGD, "audit.log"), "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def last_id():
    try:
        return int(open(os.path.join(STATE, "last")).read())
    except Exception:
        return 0


def set_last(n):
    open(os.path.join(STATE, "last"), "w").write(str(n))


def edit(mid, text):
    try:
        api("editMessageText", chat_id=CHAT, message_id=mid, text=text, disable_web_page_preview="true")
    except Exception as e:
        err(f"edit: {type(e).__name__}")


def run(n, cmd, timeout, mid):
    t0 = time.time()
    p = subprocess.Popen(["bash", "-c", cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True, cwd=STATE)
    note = ""
    try:
        out, _ = p.communicate(timeout=timeout)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        rc, note = 124, f"\n[TIMEOUT {timeout}s — jarayon to'xtatildi]"
    txt = out.decode("utf-8", "replace")
    open(os.path.join(OUTD, f"{n}.txt"), "w").write(txt)
    dt = round(time.time() - t0, 1)
    audit(n=n, sha256=hashlib.sha256(cmd.encode()).hexdigest()[:16], cmd=cmd[:300], rc=rc, sec=dt, out_len=len(txt))
    head = f"RES {n} rc={rc} {dt}s len={len(txt)}{note}\n"
    body = txt if len(head) + len(txt) <= LIMIT else f"...[qisqartirildi, to'liq: out/{n}.txt]\n" + txt[-(LIMIT - len(head) - 80):]
    edit(mid, head + body)


def main():
    busy = threading.Lock()
    while True:
        t_loop = time.time()
        open(os.path.join(STATE, "heartbeat"), "w").write(str(int(time.time())))
        try:
            pm = api("getChat", chat_id=CHAT).get("result", {}).get("pinned_message") or {}
            text, mid = pm.get("text", ""), pm.get("message_id")
            m = re.match(r"RUN (\d+)(?: t=(\d+))?\n(.*)", text, re.S)
            if m and int(m.group(1)) > last_id() and not busy.locked():
                n = int(m.group(1))
                set_last(n)
                author = (pm.get("from") or {}).get("id")
                if author != BOT_ID:
                    audit(n=n, rejected="author", author=author)
                    edit(mid, f"RES {n} RAD ETILDI: buyruq botning o'zidan emas")
                elif os.path.exists(STOP):
                    audit(n=n, rejected="STOP")
                    edit(mid, f"RES {n} TO'XTATILGAN: {STOP} fayli bor")
                else:
                    t = min(int(m.group(2) or DEFAULT_T), MAX_T)
                    edit(mid, f"RES {n} ishlayapti... (limit {t}s)")
                    cmd = m.group(3)

                    def job():
                        with busy:
                            run(n, cmd, t, mid)
                    threading.Thread(target=job, daemon=True).start()
        except Exception as e:
            err(f"loop: {type(e).__name__}")
        dt = time.time() - t_loop
        if dt > 10:
            err(f"slow loop {dt:.0f}s")
        time.sleep(3)


if __name__ == "__main__":
    main()
