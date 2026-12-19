# 15.11: 8-sinf tarix pilot (trd_8_004) — Sardor ovozi, so'z vaqtlari, SRT.
import asyncio, json, re, sys, subprocess
import edge_tts
VOICE = "uz-UZ-SardorNeural"
RATE = sys.argv[1] if len(sys.argv) > 1 else "+0%"
def tts_norm(t):
    for a, b in (("o‘","oʻ"),("g‘","gʻ"),("O‘","Oʻ"),("G‘","Gʻ"),("’","ʼ")):
        t = t.replace(a, b)
    return t
def kor(t):  # ekranda ko'rinish
    return t.replace("ʻ","‘").replace("ʼ","’").replace("'", "‘")
def key(t):
    return re.sub(r"[«»,.:;!?—\-]", "", kor(t)).lower()
IBORA = [  # so'z bilan o'qilgan raqamlar subtitrda raqam bo'lib chiqadi
    ("bir ming ikki yuz yigirma birinchi", "1221-", True),
    ("qirq besh minglik", "45 minglik", False), ("o‘n minglik", "10 minglik", False),
    ("o‘n ming", "10 ming", False), ("to‘rt ming", "4 ming", False),
    ("o‘n sakkizdan yigirma metrgacha", "18–20 metrgacha", False), ("yigirma metrli", "20 metrli", False),
    ("uch yuzga", "300 ga", False), ("uch yuz", "300", False), ("yetti yuz", "700", False),
    ("o‘n olti", "16", False), ("o‘n bir", "11", False), ("o‘n yetti", "17", False),
    ("o‘n to‘rttasida", "14 tasida", False), ("o‘n to‘rttasi", "14 tasi", False),
]
async def bir(i):
    txt = tts_norm(open(f"matn_{i}.txt").read().strip())
    try:
        c = edge_tts.Communicate(txt, VOICE, rate=RATE, boundary="WordBoundary")
    except TypeError:
        c = edge_tts.Communicate(txt, VOICE, rate=RATE)
    w = []
    with open(f"xom_{i}.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                w.append([ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, kor(ch["text"])])
    json.dump(w, open(f"sozlar_{i}.json", "w"), ensure_ascii=False)
    # raqam iboralarini birlashtirish
    t, j = [], 0
    while j < len(w):
        ok = False
        for ib, disp, keyingi in IBORA:
            n = len(ib.split())
            if [key(x[2]) for x in w[j:j+n]] == ib.split():
                if keyingi and j+n < len(w):
                    t.append([w[j][0], w[j+n][1], disp + w[j+n][2]]); j += n+1
                else:
                    t.append([w[j][0], w[j+n-1][1], disp]); j += n
                ok = True; break
        if not ok:
            t.append(w[j]); j += 1
    # bo'laklarga bo'lish
    bl, cur = [], []
    for k, x in enumerate(t):
        if cur and (len(cur) >= 4 or len(" ".join(y[2] for y in cur+[x])) > 26 or x[0]-cur[-1][1] > 0.35):
            bl.append(cur); cur = []
        cur.append(x)
    if cur: bl.append(cur)
    srt = []
    for k, b in enumerate(bl):
        s, e = b[0][0], b[-1][1]
        nx = bl[k+1][0][0] if k+1 < len(bl) else e + 2
        e = min(max(e, s + 1.2), nx - 0.04) if nx - e < 1.5 else max(e, s + 1.2)
        if nx - e < 0.3: e = nx - 0.04
        f = lambda v: "%02d:%02d:%02d,%03d" % (v//3600, v%3600//60, v%60, round((v-int(v))*1000) % 1000)
        srt.append(f"{k+1}\n{f(s)} --> {f(e)}\n{' '.join(y[2] for y in b)}\n")
    open(f"subtitr_{i}.srt", "w").write("\n".join(srt))
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"xom_{i}.mp3","-af","highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-b:a","192k",f"ovoz_{i}.mp3"], check=True)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"ovoz_{i}.mp3"]).decode())
    m = subprocess.run(["ffmpeg","-nostats","-i",f"ovoz_{i}.mp3","-af","ebur128","-f","null","-"], capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]
    print(f"qism {i}: {d:.1f} s, {len(w)} so'z, {len(bl)} subtitr, {lufs} LUFS")
async def main():
    for i in (1, 2, 3): await bir(i)
asyncio.run(main())
