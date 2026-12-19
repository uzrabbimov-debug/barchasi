# -*- coding: utf-8 -*-
"""Matematika vebinari HTML taqdimotini yig'adi.

    python tools/materials/vebinar_matematika_qur.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika import ILDIZ, olcha        # noqa: E402

ANDOZA = ILDIZ / "brand" / "vebinar" / "vebinar-taqdimot.html"
NATIJA = ILDIZ / "brand" / "vebinar" / "matematika-misollar.html"

USTOZ = "Nodir Nasimov"
ADMIN = "@nnadminnn"
NARX = "100 000"
NARX_ESKI = "200 000"
MUDDAT = "30 daqiqa"
KARTA = "9860 3501 4522 6394"
KARTA_EGASI = "SOHIBJON RABBIMOV"

# ── qo'shimcha uslub (formula va yangi slaydlar uchun) ────────────
QOSH_CSS = r"""
/* ═══════════ FORMULA ═══════════ */
.fm{font-family:var(--shrift-mono);font-weight:600;color:var(--siyoh-yorqin);
  white-space:nowrap}
.fm.blok{display:block;text-align:center;margin:16px 0;font-size:1.12em;
  white-space:normal}
.fn{font-family:var(--shrift-matn);font-weight:600;font-style:normal;
  margin-right:.12em}
.tx{font-family:var(--shrift-matn);font-weight:400}
.fr{display:inline-flex;flex-direction:column;vertical-align:-0.52em;
  text-align:center;margin:0 .18em;line-height:1.12}
.fr-s{padding:0 .22em;border-bottom:1.4px solid currentColor}
.fr-m{padding:0 .22em}
.rd{display:inline-flex;align-items:flex-start;margin:0 .06em}
.rd-i{border-top:1.4px solid currentColor;padding:.09em .16em 0 .1em;
  margin-top:.12em}
.rd-d{font-size:.66em;vertical-align:.85em;margin-right:-.34em}
sup{font-size:.72em;line-height:0}
sub{font-size:.72em;line-height:0}

/* ═══════════ DARAJA BELGISI ═══════════ */
.daraja{
  font-family:var(--shrift-sarlavha);font-size:13px;letter-spacing:.16em;
  text-transform:uppercase;padding:4px 11px;border-radius:2px;font-weight:700;
}
.daraja.oson{background:rgba(27,138,90,.15);color:#0F5C3C;
  border:1px solid rgba(27,138,90,.4)}
.daraja.qiyin{background:rgba(179,64,47,.13);color:#8E2E20;
  border:1px solid rgba(179,64,47,.42)}
.tunli .daraja.oson{background:rgba(27,138,90,.24);color:#7BE0B0;border-color:#1B8A5A}
.tunli .daraja.qiyin{background:rgba(217,155,31,.2);color:var(--oltin-och);
  border-color:var(--oltin)}

/* ═══════════ FORMAT SLAYDI ═══════════ */
.format{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;flex:1;
  align-content:center}
.fk{background:var(--varaq-oq);border:1px solid rgba(35,42,107,.16);
  padding:26px 24px;display:flex;flex-direction:column;gap:12px}
.fk .n{font-family:var(--shrift-sarlavha);font-size:44px;color:var(--oltin);
  font-variation-settings:"wght" 700,"wdth" 85;line-height:1}
.fk .b{font-family:var(--shrift-sarlavha);font-size:25px;color:var(--siyoh);
  text-transform:uppercase;font-variation-settings:"wght" 700,"wdth" 88}
.fk .t{font-size:18.5px;color:var(--kul);line-height:1.42}

/* ═══════════ MAVZULAR RO'YXATI ═══════════ */
.mavzular{display:grid;grid-template-columns:1fr 1fr;gap:9px 26px;margin-top:14px}
.mv{display:grid;grid-template-columns:36px 1fr;gap:14px;align-items:baseline;
  padding:11px 0;border-bottom:1px solid rgba(35,42,107,.13)}
.mv .n{font-family:var(--shrift-sarlavha);font-size:22px;color:var(--oltin);
  font-variation-settings:"wght" 700,"wdth" 85}
.mv .t{font-size:21px;color:var(--siyoh);font-weight:500}

/* ═══════════ RO'YXATGA YOZILISH ═══════════ */
.royxat{display:grid;grid-template-columns:1.06fr .94fr;gap:34px;flex:1;
  align-items:center}
.royxat h2{margin-bottom:18px}
.rz{display:grid;grid-template-columns:32px 1fr;gap:15px;align-items:start;
  font-size:21px;color:var(--varaq);line-height:1.42;margin-bottom:15px}
.rz .b{width:26px;height:26px;display:grid;place-items:center;
  background:var(--oltin);color:var(--tun);font-weight:700;font-size:15px;
  margin-top:2px}
.narx-karta{background:var(--oltin);color:var(--tun);padding:32px 30px;
  text-align:center}
.narx-karta .eski{font-size:22px;opacity:.62;text-decoration:line-through}
.narx-karta .yangi{font-family:var(--shrift-sarlavha);font-size:82px;
  line-height:.96;font-variation-settings:"wght" 700,"wdth" 85;
  font-variant-numeric:tabular-nums;margin:4px 0}
.narx-karta .som{font-size:23px;font-weight:600}
.narx-karta .shart{margin-top:18px;padding-top:16px;
  border-top:2px solid rgba(13,18,48,.28);font-size:19px;line-height:1.4}
.narx-karta .shart b{font-size:22px}
.aloqa-katta{margin-top:14px;font-family:var(--shrift-mono);font-size:24px;
  font-weight:700;color:var(--oltin)}
.karta-blok{
  background:var(--varaq);border-left:7px solid var(--oltin);
  padding:18px 24px;margin-top:20px;
}
.karta-blok .yorliq{
  font-family:var(--shrift-sarlavha);font-size:12.5px;letter-spacing:.2em;
  text-transform:uppercase;color:var(--kul);
}
.karta-blok .raqam{
  font-family:var(--shrift-mono);font-size:38px;font-weight:700;color:var(--tun);
  letter-spacing:.01em;margin:5px 0 3px;font-variant-numeric:tabular-nums;
}
.karta-blok .egasi{font-size:17px;color:var(--siyoh)}

/* ═══════════ IMTIHONDAGI O'RNI ═══════════ */
.orin{
  font-family:var(--shrift-mono);font-size:14px;font-weight:700;
  color:var(--tun);background:var(--oltin);padding:4px 10px;border-radius:2px;
  letter-spacing:.02em;
}
.orin em{font-style:normal;opacity:.72;font-weight:600;margin-left:5px}

/* ═══════════ 45 SAVOLLIK XARITA ═══════════ */
.xr{display:flex;flex-direction:column;gap:20px;flex:1;justify-content:center}
.xr-panjara{display:grid;grid-template-columns:repeat(15,1fr);gap:6px}
.xk{
  aspect-ratio:1;display:grid;place-items:center;font-family:var(--shrift-mono);
  font-size:15px;font-weight:600;color:var(--kul);background:var(--varaq-oq);
  border:1px solid rgba(35,42,107,.16);font-variant-numeric:tabular-nums;
}
.xk.bor{background:var(--oltin);color:var(--tun);border-color:var(--oltin);
  font-weight:700}
.xk.ochiq{border-style:dashed}
.xr-izoh{display:flex;gap:28px;font-size:16px;color:var(--kul);align-items:center}
.xr-izoh span{display:flex;align-items:center;gap:8px}
.xr-nm{width:15px;height:15px;background:var(--oltin);border:1px solid var(--oltin)}
.xr-nm.bosh{background:var(--varaq-oq);border-color:rgba(35,42,107,.3)}
.xr-nm.chiz{background:transparent;border:1px dashed var(--kul)}
.xr-jadval{display:grid;grid-template-columns:1fr 1fr;gap:6px 26px}
.xj{display:grid;grid-template-columns:76px 1fr;gap:13px;align-items:baseline;
  padding:8px 0;border-bottom:1px solid rgba(35,42,107,.12);font-size:18.5px}
.xj .o{font-family:var(--shrift-mono);font-weight:700;color:var(--oltin);
  background:rgba(217,155,31,.14);padding:2px 7px;text-align:center;
  font-variant-numeric:tabular-nums}
.xj .m{color:var(--siyoh)}
"""

# ── yangi slayd turlari ──────────────────────────────────────────
QOSH_JS = r"""
TUR.ustoz2 = (s,c) => ({cls:"varaqli", html:
  qosh(c.nom,"",c.raqam) + `<div class="ustoz">
    <div class="ustoz-chap">
      <h2>Kim gapiryapti</h2>
      <div class="ism">${s.ism}</div>
      <div class="lavozim">${s.lavozim}</div>
      <p style="margin-top:22px;font-size:20px;color:var(--kul);line-height:1.5">${s.gap}</p>
    </div>
    <div class="dalillar">${s.dalillar.map(d=>
      `<div class="dalil"><span class="son">${d[0]}</span><span class="tavsif">${d[1]}</span></div>`).join("")}</div>
  </div>`});

TUR.mavzular = (s,c) => ({cls:"varaqli", html:
  qosh(c.nom,"",c.raqam) + `<h2>${s.nom}</h2>
  <div class="reja-izoh">${s.izohMatn}</div>
  <div class="mavzular">${s.royxat.map((m,i)=>
    `<div class="mv"><span class="n">${i+1}</span><span class="t">${m}</span></div>`).join("")}</div>`});

TUR.format = (s,c) => ({cls:"varaqli", html:
  qosh(c.nom,"",c.raqam) + `<h2>${s.nom}</h2>
  <div class="format">${s.kartalar.map((k,i)=>
    `<div class="fk"><span class="n">${i+1}</span><span class="b">${k[0]}</span><span class="t">${k[1]}</span></div>`).join("")}</div>`});

TUR.misol = (s,c) => ({cls:"varaqli", html:
  `<div class="qosh"><div class="qosh-chap"><span class="vaqt">${chip(s.vaqt)}</span>
     <span class="qosh-nom">${s.mavzu}</span>
     <span class="daraja ${s.daraja}">${s.daraja}</span>
     <span class="orin">MS · ${s.orin}<em>${s.chastota}</em></span></div>
   <span class="qosh-raqam">${c.raqam}</span></div>
   <div class="karta" style="flex:1;display:flex;flex-direction:column">
     <div class="savol-matn">${s.sav}</div>
     <div class="variantlar">${s.var.map((v,i)=>
       `<div class="variant${i===s.togri&&s.ochiq?" togri":""}"><span class="harf">${"ABCD"[i]}</span><span>${v}</span></div>`).join("")}</div>
     <div class="savol-manba"><span>Savol bazadan · id ${s.qid}</span>
       <span class="chaqiriq">${s.chaq||"Javobingizni chatga yozing"}</span></div>
   </div>`});

TUR.yechim2 = (s,c) => ({cls:"varaqli", html:
  `<div class="qosh"><div class="qosh-chap"><span class="vaqt">${chip(s.vaqt)}</span>
     <span class="qosh-nom">${s.mavzu} — yechim</span>
     <span class="daraja ${s.daraja}">${s.daraja}</span>
     <span class="orin">MS · ${s.orin}<em>${s.chastota}</em></span></div>
   <span class="qosh-raqam">${c.raqam}</span></div>
   <div class="qadamlar">${s.qadamlar.map((q,i)=>
     `<div class="qadam"><span class="qadam-n">${i+1}</span><span class="qadam-m">${q}</span></div>`).join("")}</div>
   <div class="javob-lenta"><span class="yorliq">Javob</span>
     <span class="qiymat">${"ABCD"[s.togri]}) ${s.javob}</span></div>`});

TUR.xarita45 = (s,c) => ({cls:"varaqli", html:
  qosh(c.nom,"",c.raqam) + `<h2>${s.nom}</h2>
  <div class="reja-izoh">${s.izohMatn}</div>
  <div class="xr">
    <div class="xr-panjara">${Array.from({length:45},(_,i)=>{
      const n=i+1, bor=s.qamrov.includes(n), ochiq=n>=36;
      return `<div class="xk${bor?" bor":""}${ochiq?" ochiq":""}">${n}</div>`;
    }).join("")}</div>
    <div class="xr-izoh">
      <span><i class="xr-nm"></i> bugun ishlaymiz (${s.qamrov.length} ta o'rin)</span>
      <span><i class="xr-nm bosh"></i> qolgan savollar</span>
      <span><i class="xr-nm chiz"></i> 36-45: ochiq savollar (variantsiz)</span>
    </div>
    <div class="xr-jadval">${s.jadval.map(j=>
      `<div class="xj"><span class="o">${j[0]}</span><span class="m">${j[1]}</span></div>`).join("")}</div>
  </div>`});

TUR.royxat = (s,c) => ({cls:"tunli", html:
  qosh(c.nom, s.vaqt, c.raqam) + `<h2>${s.nom}</h2>
  <div class="royxat">
    <div>
      ${s.qadamlar.map((q,i)=>
        `<div class="rz"><span class="b">${i+1}</span><span>${q}</span></div>`).join("")}
      <div class="karta-blok">
        <div class="yorliq">Humo karta</div>
        <div class="raqam">${s.karta}</div>
        <div class="egasi">${s.egasi}</div>
      </div>
      <div class="aloqa-katta">Chek: ${s.admin}</div>
    </div>
    <div class="narx-karta">
      <div class="eski">${s.eski} so'm</div>
      <div class="yangi">${s.yangi}</div>
      <div class="som">so'm</div>
      <div class="shart"><b>${s.muddat}</b> ichida to'lov qilganlar uchun</div>
    </div>
  </div>`});
"""


def slaydlar() -> list[dict]:
    ms = olcha()
    mavzular, korilgan = [], set()
    for m in ms:
        if m["mavzu"] not in korilgan:
            korilgan.add(m["mavzu"])
            mavzular.append(m["mavzu"])

    s = [
     {"t": "muqova", "ust": "Milliy sertifikat · Bepul jonli dars",
      "fan": "MATEMA<em>TIKA</em>", "kun": "22", "oy": "avgust", "soat": "20:00",
      "shior": "Bugun nazariya yo'q. <b>16 ta real savol</b> — sakkiz mavzudan, "
               "har biridan bittadan oson va bittadan qiyin.",
      "izoh": "Efirdan 2 daqiqa oldin shu slayd tursin. Boshlanganda: "
              "<em>«Bugun sizga qoida o'rgatmayman. Birga misol ishlaymiz. "
              "Har misolni avval o'zingiz urinib ko'rasiz, keyin birga "
              "yechamiz.»</em> Ovoz va ekranni tekshiring."},

     {"t": "ustoz2", "ism": USTOZ, "lavozim": "Matematika o'qituvchisi",
      "gap": "«Matematika qo'rqinchli fan emas. Uni ko'pincha noto'g'ri, "
             "murakkab qilib tushuntirishadi. Aslida har bir mavzuning "
             "ortida oddiy va mantiqli g'oya turadi.»",
      "dalillar": [["10+", "yillik o'qituvchilik tajribasi"],
                   ["[A+]", "Milliy sertifikat natijasi — [ball]"],
                   ["[N]", "tayyorlangan shogird"],
                   ["[toifa]", "toifali o'qituvchi"]],
      "izoh": "<b>2 daqiqadan oshmasin.</b> Ishonch regaliyadan emas, keyingi "
              "70 daqiqadagi foydadan keladi. Qavslardagi joylarni to'ldiring."},

     {"t": "mavzular", "nom": "Bugun qaysi mavzulardan ishlaymiz",
      "izohMatn": "Har mavzudan <b>ikkita</b> savol: bittasi oson — usulni "
                  "ko'rsatadi, ikkinchisi qiyin — usulni sinaydi.",
      "royxat": mavzular,
      "izoh": "Ro'yxatni o'qib chiqing va so'rang: <em>«Qaysi biri sizga "
              "eng qiyin?»</em> Chatdagi javoblarni eslab qoling — o'sha "
              "mavzuga kelganda o'sha odamning ismini ayting."},

     {"t": "format", "nom": "Qanday ishlaymiz",
      "kartalar": [
        ["Savol", "Ekranda savol chiqadi. Variantlar yopiq. Sizga "
                  "60 soniya — javobni chatga yozasiz."],
        ["Yechim", "Birga yechamiz. Har qadam alohida — qaysi formuladan "
                   "va nega foydalanganimiz aytiladi."],
        ["Javob", "To'g'ri variant ochiladi. Adashgan bo'lsangiz — "
                  "qayerda adashganingiz ko'rinadi."]],
      "izoh": "Qoidani aniq belgilang. <em>«Iltimos, javobni ko'rmasdan "
              "urinib ko'ring. Yechimni ko'rish oson, o'zi yechish qiyin — "
              "lekin imtihonda faqat ikkinchisi ishlaydi.»</em>"},
    ]

    # imtihon xaritasi — qaysi savol o'rniga tayyorlanamiz
    qamrov, mavzu_orin = [], {}
    for m in ms:
        qamrov += m["orinlar"]
        mavzu_orin.setdefault(m["mavzu"], set()).update(m["orinlar"])
    qamrov = sorted(set(qamrov))
    jadval = [[", ".join(str(o) for o in sorted(orinlar)), mavzu]
              for mavzu, orinlar in mavzu_orin.items()]
    s.append({
      "t": "xarita45", "nom": "Bugungi savollar imtihonning qayerida",
      "izohMatn": f"Milliy sertifikat matematikasida <b>45 ta savol</b> bor. "
                  f"Bugungi 16 misol shulardan <b>{len(qamrov)} ta o'rinni</b> "
                  f"qoplaydi — bazadagi savol o'rni xaritasi bo'yicha.",
      "qamrov": qamrov, "jadval": jadval,
      "izoh": "Bu slayd — vebinarning eng ishonch beradigan joyi. "
              "<em>«Men savollarni tasodifan tanlamadim. Bazada har misol "
              "turi imtihonning qaysi savoliga tushishi yozilgan.»</em> "
              "Panjarani ko'rsating: <em>«Oltin kataklar — bugun ishlaydigan "
              "joylarimiz. 36-dan keyingilari — ochiq savollar, variant yo'q, "
              "javobni o'zingiz yozasiz.»</em>"})

    for m in ms:
        s.append({"t": "misol", "mavzu": m["mavzu"], "daraja": m["daraja"],
                  "vaqt": m["vaqt"], "sav": m["sav"], "var": m["var"],
                  "togri": m["togri"], "qid": m["qid"], "ochiq": False,
                  "orin": m["orin"], "chastota": m["chastota"],
                  "izoh": m["izoh"] or "Savolni o'qing va 60 soniya kuting."})
        s.append({"t": "yechim2", "mavzu": m["mavzu"], "daraja": m["daraja"],
                  "vaqt": m["vaqt"], "qadamlar": m["qadamlar"],
                  "javob": m["javob"], "togri": m["togri"],
                  "orin": m["orin"], "chastota": m["chastota"],
                  "izoh": "Har qadamni doskada takrorlang. Oxirgi qadamdan "
                          "keyin so'rang: <em>«Tushunarli bo'ldimi?»</em> — "
                          "chatda «+» yozdiring."})

    s += [
     {"t": "gap", "katta": "16 ta savol.<br>Bittasi ham <em>tasodifiy emas</em>.",
      "past": "Har biri Milliy sertifikat bazasidan olindi va imtihonning "
              "aniq savol o'rniga bog'langan: 4, 6, 7, 11, 13, 14, 15, 36, "
              "37 va 38-savollar.",
      "izoh": "Sotuvga o'tish nuqtasi. Pauza qiling. <em>«Bugun 16 tasini "
              "yechdik. Bazada 20 mingdan ortiq — va har biriga xuddi shunday "
              "yechim yozilgan.»</em>"},

     {"t": "royxat", "vaqt": "80:00", "nom": "Ro'yxatga yozilish",
      "qadamlar": [
        f"Kartaga <b>{NARX} so'm</b> o'tkazing",
        f"Chek rasmini <b>{ADMIN}</b> ga yuboring",
        "<b>Yopiq kanalga</b> qo'shilasiz"],
      "admin": ADMIN, "eski": NARX_ESKI, "yangi": NARX, "muddat": MUDDAT,
      "karta": KARTA, "egasi": KARTA_EGASI,
      "izoh": "Chegirmani aniq ayting: <em>«Odatdagi narx 200 ming. "
              "Bugun efirda bo'lganlar uchun — 100 ming.»</em> "
              "Bosim o'tkazmang: <em>«Bugungi 16 ta misol o'zi yetarli "
              "bo'lsa — oling va ishlating, menga hech narsa qarzdor "
              "emassiz.»</em> Keyin narxni ayting. Admin havolasini chatga "
              "ham tashlang va ekranni <b>uzoq ushlang</b> — skrinshot "
              "olishadi."},

     {"t": "yakun", "matn": "Rahmat", "aloqa": [
        ["Admin", ADMIN], ["Kirish", "Yopiq kanal"], ["Muddat", MUDDAT]],
      "izoh": "Savol-javob. Chatdagi savollarga javob bering. Efirni "
              "to'satdan yopmang — muddat tugagunga qadar admin javob "
              "berishini eslating."},
    ]
    return s


def qur() -> None:
    andoza = ANDOZA.read_text("utf-8")
    css = andoza[andoza.index("<style>") + 7:andoza.index("</style>")]
    js_bosh = andoza[andoza.index("<script>") + 8:andoza.index("/* ══════════ v–t")]
    js_oxir = andoza[andoza.index("const sahna    ="):]

    # dek tugmalari o'rniga fan yorlig'i
    panel_bosh = andoza.index('<div class="deklar"')
    panel_oxir = andoza.index('<div class="panel-ong">')
    tana = andoza[andoza.index("<header class=\"panel\">"):andoza.index("</script>")]
    tana = tana.replace(andoza[panel_bosh:panel_oxir],
                        '<div class="fan-yorliq"><b>MATEMATIKA</b>'
                        '<span>22-avgust · 20:00</span></div>\n  ')
    tana = tana[:tana.index("<script>") + 8]

    yorliq_css = """.fan-yorliq{display:flex;align-items:baseline;gap:12px}
.fan-yorliq b{font-family:var(--shrift-sarlavha);font-size:20px;
  letter-spacing:.13em;font-variation-settings:"wght" 700,"wdth" 85;
  text-transform:uppercase;color:var(--ch-matn)}
.fan-yorliq span{font-family:var(--shrift-mono);font-size:13px;color:var(--ch-past)}
"""
    css = css.replace(".panel-ong{", yorliq_css + ".panel-ong{", 1)
    css += QOSH_CSS

    dek = {"nom": "Matematika · 22-avgust", "slaydlar": slaydlar()}
    js = (js_bosh + QOSH_JS
          + "\nconst DEKLAR = [" + json.dumps(dek, ensure_ascii=False) + "];\n"
          + js_oxir)

    # bitta dek — dek almashtirish kodini olib tashlaymiz
    for kes in (
        'document.querySelectorAll(".dek-tug").forEach(b=>\n'
        '  b.addEventListener("click", ()=> dekTanla(+b.dataset.dek)));\n\n',
        'function dekTanla(i){\n  dek = i; joriy = 0;\n'
        '  document.querySelectorAll(".dek-tug").forEach((b,j)=>\n'
        '    b.setAttribute("aria-selected", j===i ? "true" : "false"));\n'
        '  chiz(); chopTayyorla();\n}\n\n',
        '  else if(k==="1"||k==="2"||k==="3") dekTanla(+k-1);\n',
        '  document.querySelectorAll(".dek-tug").forEach((b,j)=>\n'
        '    b.setAttribute("aria-selected", j===dek ? "true" : "false"));\n',
    ):
        js = js.replace(kes, "")
    js = js.replace(
        "  const m = /^#(\\d)-(\\d+)$/.exec(location.hash);\n"
        "  if(m){\n    const d = +m[1]-1, s = +m[2]-1;\n"
        "    if(DEKLAR[d]){ dek = d; joriy = Math.min(Math.max(s,0), "
        "DEKLAR[d].slaydlar.length-1); }\n  }\n",
        "  const m = /^#(\\d+)$/.exec(location.hash);\n"
        "  if(m) joriy = Math.min(Math.max(+m[1]-1, 0), "
        "DEKLAR[0].slaydlar.length-1);\n")
    js = js.replace("location.hash = `${dek+1}-${joriy+1}`;",
                    "location.hash = String(joriy+1);")

    chiq = ("<title>Sakkiz Mavzu, O'n Olti Savol</title>\n<style>" + css
            + "</style>\n" + tana + js + "</script>\n")
    NATIJA.write_text(chiq, "utf-8")
    print("%s — %d slayd, %.1f KB"
          % (NATIJA.name, len(dek["slaydlar"]), len(chiq.encode()) / 1024))


if __name__ == "__main__":
    qur()
