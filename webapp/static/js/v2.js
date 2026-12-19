/* =====================================================================
   UZZEHN Mini App — v2 yordamchilari (03.11.2026)
   Harakat (motion), halqa, sanoq, skeleton, Telegram BackButton va
   Zehan Coin sahifasi. Hech bir hisob-kitob shu yerda qilinmaydi:
   raqamlar serverdan keladi, bu fayl faqat ko‘rsatadi.
   ===================================================================== */
(function () {
    'use strict';
    const tg = window.Telegram && window.Telegram.WebApp;
    const harakatsiz = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const esc = (s) => String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#039;');
    const son = (n) => Number(n || 0).toLocaleString('ru-RU').replace(/,/g, ' ');

    /* ---------- Telegram: ranglar, ko‘rinish maydoni, BackButton ---------- */
    const NAVY = '#0C112F';
    function rangla() {
        if (!tg) return;
        if (window.uzSxema) { window.uzSxema(); return; }
        try { tg.setHeaderColor(NAVY); } catch (e) {}
    }
    function balandlik() {
        const h = (tg && (tg.viewportStableHeight || tg.viewportHeight)) || window.innerHeight;
        document.documentElement.style.setProperty('--tg-vh', h + 'px');
    }
    // Pastki paneldagi to‘rt bo‘lim — ular «ildiz»: orqaga tugmasi kerak emas.
    const ILDIZ = new Set(['home', 'journey', 'profile', 'menyu']);
    let orqagaUlangan = false;
    function orqaTugma(page) {
        if (!tg || !tg.BackButton) return;
        try {
            if (!orqagaUlangan) {
                tg.BackButton.onClick(() => {
                    haptik('light');
                    if (typeof window.orqaga === 'function') window.orqaga();
                });
                orqagaUlangan = true;
            }
            if (ILDIZ.has(page)) tg.BackButton.hide(); else tg.BackButton.show();
        } catch (e) {}
    }
    function haptik(tur) {
        if (!tg || !tg.HapticFeedback) return;
        try {
            if (tur === 'success' || tur === 'error' || tur === 'warning') tg.HapticFeedback.notificationOccurred(tur);
            else if (tur === 'selection') tg.HapticFeedback.selectionChanged();
            else tg.HapticFeedback.impactOccurred(tur || 'light');
        } catch (e) {}
    }

    /* ---------- harakat yordamchilari ---------- */
    function stagger(el) {
        if (!el) return;
        el.classList.add('v2-stagger');
        Array.prototype.forEach.call(el.children, (c, i) => c.style.setProperty('--i', Math.min(i, 14)));
    }
    function sana(el, oxiri, opts = {}) {
        if (!el) return;
        const fmt = opts.fmt || ((x) => son(Math.round(x)));
        const qoshimcha = opts.suffix || '';
        oxiri = Number(oxiri || 0);
        if (harakatsiz() || oxiri === 0) { el.textContent = fmt(oxiri) + qoshimcha; return; }
        const davom = opts.ms || 750;
        const t0 = performance.now();
        const qadam = (t) => {
            const k = Math.min(1, (t - t0) / davom);
            const e = 1 - Math.pow(1 - k, 3);
            el.textContent = fmt(oxiri * e) + qoshimcha;
            if (k < 1) requestAnimationFrame(qadam);
        };
        requestAnimationFrame(qadam);
    }
    /* Halqa: foiz (0–100), chegara (ixtiyoriy, masalan 80). */
    function halqa(foiz, opts = {}) {
        const r = 70, c = 2 * Math.PI * r;
        const f = Math.max(0, Math.min(100, Math.round(foiz || 0)));
        const rang = f >= (opts.chegara || 80) ? '#34D399' : (f >= 50 ? '#38BDF8' : '#F87171');
        const chegara = opts.chegara
            ? (() => {
                const a = (opts.chegara / 100) * 2 * Math.PI;
                const x1 = 80 + (r - 9) * Math.cos(a), y1 = 80 + (r - 9) * Math.sin(a);
                const x2 = 80 + (r + 9) * Math.cos(a), y2 = 80 + (r + 9) * Math.sin(a);
                return `<line class="chegara" x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}"/>`;
            })()
            : '';
        return `<div class="v2-ring" data-foiz="${f}">
            <svg viewBox="0 0 160 160" aria-hidden="true">
              <circle class="iz" cx="80" cy="80" r="${r}" fill="none" stroke-width="12"/>
              <circle class="yoy" cx="80" cy="80" r="${r}" fill="none" stroke="${rang}" stroke-width="12"
                      stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${c.toFixed(1)}"/>
              ${chegara}
            </svg>
            <div class="v2-ring-ichi"><div class="v2-ring-foiz" data-v2-son="${f}">0%</div>
              <div class="v2-ring-izoh">${esc(opts.izoh || 'to‘g‘ri javob')}</div></div>
          </div>`;
    }
    /* DOM ga qo‘yilgandan keyin chaqiriladi: halqa va sanoqlar jonlanadi. */
    function jonlantir(ildiz) {
        if (!ildiz) return;
        ildiz.querySelectorAll('.v2-ring').forEach((rg) => {
            const f = Number(rg.dataset.foiz || 0);
            const yoy = rg.querySelector('.yoy');
            if (yoy) {
                const c = Number(yoy.getAttribute('stroke-dasharray'));
                const nishon = c * (1 - f / 100);
                if (harakatsiz()) yoy.style.strokeDashoffset = nishon;
                else requestAnimationFrame(() => requestAnimationFrame(() => { yoy.style.strokeDashoffset = nishon; }));
            }
        });
        ildiz.querySelectorAll('[data-v2-son]').forEach((el) => {
            const n = Number(el.dataset.v2Son || 0);
            const foizmi = el.classList.contains('v2-ring-foiz');
            sana(el, n, { suffix: foizmi ? '%' : '' });
        });
        ildiz.querySelectorAll('.v2-bar > div[data-w]').forEach((b) => {
            requestAnimationFrame(() => requestAnimationFrame(() => { b.style.width = b.dataset.w + '%'; }));
        });
    }
    function skelet(tur = 'royxat', n = 4) {
        if (tur === 'savol') {
            return `<div class="v2-skel-col" aria-busy="true" aria-label="Yuklanmoqda">
                <div class="v2-skel" style="height:40px"></div>
                <div class="v2-skel" style="height:110px"></div>
                ${'<div class="v2-skel" style="height:58px"></div>'.repeat(4)}</div>`;
        }
        if (tur === 'karta') {
            return `<div class="v2-skel-col" aria-busy="true" aria-label="Yuklanmoqda">
                <div class="v2-skel" style="height:190px;border-radius:24px"></div>
                <div class="v2-skel" style="height:120px"></div></div>`;
        }
        return `<div class="v2-skel-col" aria-busy="true" aria-label="Yuklanmoqda">${'<div class="v2-skel" style="height:64px"></div>'.repeat(n)}</div>`;
    }

    /* ---------- Zehan Coin sahifasi ---------- */
    const KUN = ['Ya', 'Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh'];
    async function loadCoin() {
        const root = document.getElementById('coin-root');
        if (!root) return;
        root.innerHTML = skelet('karta');
        let d;
        try {
            d = await window.api('/api/zehan');
        } catch (e) {
            root.innerHTML = (window.bosEkran
                ? bosEkran('⚠️', 'Zehan Coin ma’lumoti yuklanmadi', esc(e.message), 'loadCoin()')
                : `<div class="empty-state">${esc(e.message)}</div>`);
            return;
        }
        const lv = d.daraja || {};
        const ulush = lv.is_max ? 100 : Math.round((lv.in_level || 0) * 100 / Math.max(1, lv.level_span || 1));
        const qoldi = lv.is_max ? 0 : Math.max(0, (lv.next_floor || 0) - (d.balans || 0));
        const keyingi = (d.darajalar || []).find((x) => x.chegara === lv.next_floor);
        const faol = d.faollik || [];
        const eng = Math.max(1, ...faol.map((x) => x.javob || 0));
        const jamiJavob = faol.reduce((s, x) => s + (x.javob || 0), 0);
        const jamiTogri = faol.reduce((s, x) => s + (x.togri || 0), 0);
        root.innerHTML = `
          <div class="v2-tanga-hero">
            <div class="v2-tanga-belgi">💎</div>
            <div class="v2-tanga-son" data-v2-son="${Number(d.balans || 0)}">0</div>
            <div class="v2-tanga-nom">Zehan Coin balansi</div>
            <div class="v2-chiplar">
              <span class="v2-chip">🏆 Reytingda: <b>${son(d.orin)}-o‘rin</b></span>
              <span class="v2-chip oltin">${esc(lv.emoji || '')} ${esc(lv.name || '')}</span>
            </div>
            <div class="v2-daraja">
              <div class="v2-daraja-qator"><span>${lv.is_max ? 'Eng yuqori daraja' : 'Keyingi daraja: ' + esc(keyingi ? keyingi.belgi + ' ' + keyingi.nom : '')}</span>
                <span>${lv.is_max ? '' : son(qoldi) + ' Zehan Coin qoldi'}</span></div>
              <div class="v2-bar"><div data-w="${ulush}"></div></div>
              <div class="v2-darajalar">${(d.darajalar || []).map((x) =>
                  `<div class="${(d.balans || 0) >= x.chegara ? 'bor' : ''}"><span>${esc(x.belgi)}</span>${son(x.chegara)}</div>`).join('')}</div>
            </div>
          </div>
          <div class="v2-blok">
            <div class="v2-blok-sar">So‘nggi 14 kun <span>${son(jamiJavob)} ta javob · ${son(jamiTogri)} ta to‘g‘ri</span></div>
            <div class="v2-faollik">${faol.map((x, i) => {
                const h = Math.round((x.javob || 0) * 100 / eng);
                const kun = new Date(x.sana + 'T00:00:00');
                return `<div title="${esc(x.sana)}: ${x.javob} ta javob"><i class="${x.javob ? '' : 'bosh'}" style="height:${Math.max(h, 4)}%;--i:${i}"></i>
                        <small>${KUN[kun.getDay()] || ''}</small></div>`;
            }).join('')}</div>
          </div>
          <div class="v2-blok">
            <div class="v2-blok-sar">Zehan Coin qanday yig‘iladi</div>
            ${(d.qoidalar || []).map((q) => `<div class="v2-qoida"><span class="b">${esc(q.belgi)}</span>
                <span class="m">${esc(q.matn)}</span><span class="q">${esc(q.qiymat)}</span></div>`).join('')}
            ${d.eslatma ? `<p class="v2-izoh-kichik">${esc(d.eslatma)}</p>` : ''}
          </div>
          <button class="btn btn-primary btn-full" onclick="journeyStart()">🚀 O‘rganishni davom ettirish</button>
          <button class="btn btn-ghost btn-full" onclick="navigate('leaderboard')">🏆 Reytingni ko‘rish</button>`;
        jonlantir(root);
    }
    function openCoin() { haptik('light'); window.navigate('coin'); }

    /* ---------- tashqi API ---------- */
    window.v2 = { haptik, stagger, sana, halqa, jonlantir, skelet, orqaTugma, esc, son, harakatsiz };
    window.loadCoin = loadCoin;
    window.openCoin = openCoin;

    rangla();
    balandlik();
    if (tg && tg.onEvent) {
        try { tg.onEvent('viewportChanged', balandlik); } catch (e) {}
        try { tg.onEvent('themeChanged', rangla); } catch (e) {}
    }
})();
