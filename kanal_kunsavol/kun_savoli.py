"""UZZEHN «Kun savoli» kartasi (1080x1350). Foydalanish: python kun_savoli.py spec.json out.jpg"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import json, sys, os
spec=json.load(open(sys.argv[1]))
def _f(name):
    for d in ("/usr/share/fonts/opentype/inter/",):
        p=d+name
        if os.path.exists(p): return p
    raise SystemExit("font yo'q: "+name)
def F(sz,w="Bold"):
    try: return ImageFont.truetype(_f("InterDisplay-%s.otf"%w),sz)
    except SystemExit: return ImageFont.truetype(_f("Inter-%s.otf"%w),sz)
MONO=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",22)
W,H=1080,1350; L=72
BG=(248,249,253); NAVY=(12,17,47); INK=(28,33,66); MUTE=(108,116,148); ACC=(47,72,216); TINT=(236,240,255)
m=Image.new("RGB",(W,H),BG); md=ImageDraw.Draw(m)
md.ellipse((560,-320,1360,360),fill=(214,222,255)); md.ellipse((-340,960,420,1640),fill=(226,230,252)); md.ellipse((760,1080,1260,1560),fill=(232,226,250))
im=m.filter(ImageFilter.GaussianBlur(160))
noise=Image.effect_noise((W,H),6).convert("RGB")
im=ImageChops.add(im,noise,scale=1.0,offset=-128) if False else Image.blend(im,ImageChops.overlay(im,noise),0.25)
def card(box,r):
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    x0,y0,x1,y1=box; sd.rounded_rectangle((x0,y0+8,x1,y1+8),radius=r,fill=(20,30,90,28))
    sh=sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh,(0,0),sh)
    ImageDraw.Draw(im).rounded_rectangle(box,radius=r,fill=(255,255,255),outline=(226,230,244),width=2)
ev=spec["items"]; opts=spec["options"]
boxes=[]; y=512
for _ in ev: boxes.append((L,y,W-L,y+92)); y+=106
gw=(W-2*L-20)//2; oy=max(y+24,950)
for k in range(len(opts)):
    x=L+(k%2)*(gw+20); yy=oy+(k//2)*112; boxes.append((x,yy,x+gw,yy+96))
for b in boxes: card(b,22)
d=ImageDraw.Draw(im)
def track(x,y,s,f,fill,t=-3):
    for ch in s: d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)+t
d.text((L,72),"UZZEHN  /  KUN SAVOLI",font=MONO,fill=MUTE)
r=spec["date"]; d.text((W-L-d.textlength(r,font=MONO),72),r,font=MONO,fill=MUTE)
d.line((L,112,W-L,112),fill=(214,219,236),width=2)
pf=F(24,"SemiBold"); fan=spec["fan"].upper(); fw=d.textlength(fan,font=pf)+48
d.rounded_rectangle((L,146,L+fw,190),radius=22,fill=NAVY); d.text((L+24,153),fan,font=pf,fill=(255,255,255))
x2=L+fw+16; lv=spec["level"]; w2=d.textlength(lv,font=pf)+48
d.rounded_rectangle((x2,146,x2+w2,190),radius=22,fill=TINT); d.text((x2+24,153),lv,font=pf,fill=ACC)
tf=F(92,"Bold"); track(L,226,spec["title1"],tf,NAVY); track(L,326,spec["title2"],tf,ACC)
d.text((L,446),spec["sub"],font=F(30,"Medium"),fill=MUTE)
for i,(e,b) in enumerate(zip(ev,boxes),1):
    x0,y0,_,_=b
    d.rounded_rectangle((x0+22,y0+18,x0+78,y0+74),radius=16,fill=TINT)
    nf=F(34,"Bold"); d.text((x0+50-d.textlength(str(i),font=nf)/2,y0+24),str(i),font=nf,fill=ACC)
    d.text((x0+102,y0+28),e,font=F(31,"Medium"),fill=INK)
for k,(s,b) in enumerate(zip(opts,boxes[len(ev):])):
    x,yy,_,_=b
    d.text((x+28,yy+24),"ABCD"[k],font=F(38,"Bold"),fill=ACC)
    d.text((x+84,yy+27),s,font=F(36,"SemiBold"),fill=NAVY)
d.text((L,1198),spec.get("foot1","Javob bering — so‘rovnoma pastda"),font=F(30,"SemiBold"),fill=NAVY)
d.text((L,1240),spec["foot2"],font=F(26,"Medium"),fill=MUTE)
def zlogo(x0,y0,size):
    S=4; t=Image.new("RGBA",(96*S,96*S),(0,0,0,0)); td=ImageDraw.Draw(t)
    P=lambda pts:[(a*S,b*S) for a,b in pts]
    td.polygon(P([(19,17),(77,17),(77,27),(41,61),(78,61),(78,78),(20,78),(20,68),(56,34),(19,34)]),fill=(10,31,68))
    td.polygon(P([(77,27),(77,40),(56,61),(41,61)]),fill=(30,58,104))
    td.line(P([(22,77),(76,25)]),fill=(255,255,255),width=int(1.6*S))
    t=t.resize((size,size),Image.LANCZOS); im.paste(t,(x0,y0),t)
card((W-L-84,1196,W-L,1280),22); zlogo(W-L-80,1200,76)
im.convert("RGB").save(sys.argv[2],quality=94)
