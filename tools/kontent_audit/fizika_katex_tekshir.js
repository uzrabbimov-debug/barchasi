// Mini App formula tekshiruvi: KaTeX (index.html dagi bilan BIR XIL versiya
// 0.16.11) har `$...$` bo'lagini qat'iy (throwOnError) tahlil qiladi.
//
// Mini App `renderMathInElement(..., {throwOnError: false})` ishlatadi —
// xato formula ekranda QIZIL matn bo'lib chiqadi, konsolga ham tushmaydi.
// Shuning uchun release oldidan har bo'lak shu yerda tekshiriladi.
//
//   KATEX_DIR=<katex o'rnatilgan papka> node fizika_katex_tekshir.js kirish.jsonl
//   kirish: {"k": "<kalit>", "t": "<matn>"} har qatorda
//   chiqish: {"k": ..., "xato": [..]} faqat xato bo'lganlari
"use strict";
const fs = require("fs");
const path = require("path");
const katex = require(path.join(process.env.KATEX_DIR || ".", "node_modules", "katex"));

// auto-render delimiters (webapp/static/js/app.js renderMath) — o'sha tartibda
const AJRAT = [
  ["$$", "$$", true], ["$", "$", false], ["\\(", "\\)", false], ["\\[", "\\]", true],
];

function bolaklar(matn) {
  const out = [];
  let i = 0;
  while (i < matn.length) {
    let topildi = null;
    for (const [ch, o, disp] of AJRAT) {
      if (matn.startsWith(ch, i) && !(ch === "$" && i > 0 && matn[i - 1] === "\\")) {
        topildi = [ch, o, disp];
        break;
      }
    }
    if (!topildi) { i++; continue; }
    const [ch, o, disp] = topildi;
    let j = i + ch.length;
    let tugash = -1;
    while (j < matn.length) {
      if (matn.startsWith(o, j) && matn[j - 1] !== "\\") { tugash = j; break; }
      j++;
    }
    if (tugash < 0) { i += ch.length; continue; }   // yopilmagan — auto-render ham tegmaydi
    out.push({ tex: matn.slice(i + ch.length, tugash), disp });
    i = tugash + o.length;
  }
  return out;
}

const qatorlar = fs.readFileSync(process.argv[2], "utf8").split("\n").filter(Boolean);
for (const q of qatorlar) {
  const { k, t } = JSON.parse(q);
  const xato = [];
  for (const b of bolaklar(t || "")) {
    try {
      katex.renderToString(b.tex, { displayMode: b.disp, throwOnError: true, strict: "ignore" });
    } catch (e) {
      xato.push(`${b.tex.slice(0, 60)} :: ${String(e.message).slice(0, 120)}`);
    }
  }
  if (xato.length) process.stdout.write(JSON.stringify({ k, xato }) + "\n");
}
