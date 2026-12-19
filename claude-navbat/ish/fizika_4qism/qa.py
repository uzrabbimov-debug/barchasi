import pymupdf,re,json,collections
f="/opt/claude-navbat/manba/kitob/pdf/UZZEHN_FIZIKA_PREMIUM_QOLLANMA_YANGI.pdf"
d=pymupdf.open(f)
print(d[0].get_text())
toc=d.get_toc()
pat={"replacement":"\ufffd","tofu":"\u25a1","latex":r"\\(frac|sqrt|cdot|alpha|beta|times|Delta|vec|text)\b","dollar":r"\$[^$]{1,40}\$","caret_brace":r"[\^_]\{","nan":r"\bnan\b|\bNone\b|\{\{|\}\}","qmarks":r"\?\?\?"}
hits=collections.defaultdict(list); short=[]; noimg=0
for i,p in enumerate(d):
    t=p.get_text()
    for k,v in pat.items():
        if re.search(v,t): hits[k].append(i+1)
    if len(t.strip())<300: short.append((i+1,len(t.strip())))
print("HITS",{k:(len(v),v[:15]) for k,v in hits.items()})
print("SHORT",short[:40])
miss=[]
for lvl,title,pg in toc:
    if lvl==2 and not title.startswith("Ko"):
        num=title.split(" ")[0].rstrip(".")
        t=d[pg-1].get_text()
        if num not in t: miss.append((title,pg))
print("TOC_MISMATCH",miss)
fonts=set()
for i in range(0,d.page_count,40):
    for fo in d.get_page_fonts(i): fonts.add((fo[3],fo[1]))
print("FONTS",sorted(fonts)[:30])
