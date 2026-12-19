/* =====================================================================
   📚 KITOBLAR — fan → sinf → kitob → o'qish (Mini App ichida, yopiq PDF)
   ---------------------------------------------------------------------
   Original PDF brauzerga UMUMAN yuborilmaydi (IDM kabi yuklovchilar PDF javobini ushlab
   «Скачать» oynasini chiqarardi). Reader `/sessiya` dan qisqa muddatli chipta oladi va
   serverda chizilgan SAHIFA RASMLARINI (`/sahifa/{n}?w=`) Telegram imzosi + chipta bilan
   so'raydi; rasmga server watermark yozadi. Doimiy URL yo'q — rasmlar blob sifatida.
   Yuklab olish / ulashish / «asl PDF» tugmalari ATAYLAB yo'q. Bu 100% himoya emas
   (ekran surati mumkin) — shuning uchun watermark va so'rov limiti.

   Xotira: faqat ko'rinayotgan va qo'shni sahifalar olinadi; uzoqlashgan sahifa rasmlari
   bo'shatiladi (400 betlik kitob ham telefonni muzlatmaydi). Zoom kattalashsa — tiniqroq
   (kengroq) rasm qayta olinadi.
   ===================================================================== */
(function () {
    'use strict';

    const KTB = {
        fan: null,            // ochiq fan kodi
        oquvchi: null,        // reader holati
    };
    const OLDINDAN = 2;           // ko'rinayotgandan oldin/keyin shuncha bet olinadi
    const MAKS_RASM = 7;          // bir vaqtda xotirada ushlanadigan sahifa rasmlari
    const PROGRESS_KECHIKISH = 1500;
    const ZOOM_MIN = 0.6, ZOOM_MAKS = 3;

    const esc = (s) => (window.escapeHtml ? window.escapeHtml(s) : String(s ?? ''));

    function authSarlavha(qoshimcha) {
        const h = Object.assign({}, qoshimcha || {});
        const init = window.TgAuth ? TgAuth.initData() : (window.Telegram?.WebApp?.initData || '');
        if (init) h['X-Telegram-Init-Data'] = init;
        const belgi = window.TgAuth && TgAuth.belgi ? TgAuth.belgi() : '';
        if (belgi) h['X-Uzzehn-Belgi'] = belgi;
        return h;
    }

    async function sorov(yol, opt = {}) {
        const r = await fetch(yol, Object.assign({}, opt, { headers: authSarlavha(opt.headers) }));
        if (!r.ok) {
            const e = await r.json().catch(() => ({}));
            const x = new Error(e.detail || `HTTP ${r.status}`);
            x.status = r.status;
            throw x;
        }
        return r;
    }
    const json = async (yol, opt) => (await sorov(yol, opt)).json();

    function xatoMatni(e) {
        if (e && e.status === 404) return 'Kitob topilmadi yoki hali nashr qilinmagan.';
        if (e && e.status === 403) return 'Bu kitobga ruxsat yo\'q.';
        return window.TgAuth ? TgAuth.xatoMatni(e) : 'Xatolik yuz berdi.';
    }

    /* ─────────────────────────── muqovalar ─────────────────────────── */

    const MUQOVA_KESH = new Map();
    let muqovaKuzatuvchi = null;

    function muqovalarniYukla(idish) {
        if (!muqovaKuzatuvchi) {
            muqovaKuzatuvchi = new IntersectionObserver((yozuvlar) => {
                yozuvlar.forEach(y => {
                    if (!y.isIntersecting) return;
                    muqovaKuzatuvchi.unobserve(y.target);
                    muqovaQoy(y.target);
                });
            }, { rootMargin: '200px' });
        }
        idish.querySelectorAll('[data-muqova]').forEach(el => muqovaKuzatuvchi.observe(el));
    }

    async function muqovaQoy(el) {
        const id = el.dataset.muqova;
        try {
            let url = MUQOVA_KESH.get(id);
            if (!url) {
                const blob = await (await sorov(`/api/kitoblar/${id}/muqova`)).blob();
                url = URL.createObjectURL(blob);
                MUQOVA_KESH.set(id, url);
            }
            const img = new Image();
            img.alt = '';
            img.draggable = false;
            img.src = url;
            el.innerHTML = '';
            el.appendChild(img);
        } catch (e) { /* muqovasiz qoladi — 📖 belgisi turadi */ }
    }

    /* ─────────────────────────── kartalar ─────────────────────────── */

    function progressMatni(p, jami) {
        if (!p) return '';
        if (p.tugatilgan) return '<div class="ktb-prog ktb-prog-tugadi">✓ O\'qib chiqilgan</div>';
        return `<div class="ktb-prog"><div class="ktb-prog-bar"><i style="width:${Math.min(100, p.foiz)}%"></i></div>
                <span>${p.sahifa} / ${p.jami || jami} · ${Math.round(p.foiz)}%</span></div>`;
    }

    function kitobKarta(k) {
        const davom = k.progress && !k.progress.tugatilgan && k.progress.sahifa > 1;
        return `<article class="ktb-karta" data-kitob="${k.id}">
            <div class="ktb-muqova" ${k.muqova ? `data-muqova="${k.id}"` : ''}><span>📖</span></div>
            <div class="ktb-karta-mat">
                <div class="ktb-nom">${esc(k.nom)}</div>
                ${k.tavsif ? `<div class="ktb-tavsif">${esc(k.tavsif)}</div>` : ''}
                <div class="ktb-meta">${k.fan.ikonka} ${esc(k.fan.nom)}${k.sinf ? ` · ${k.sinf}-sinf` : ''} · ${k.sahifalar} sahifa</div>
                ${progressMatni(k.progress, k.sahifalar)}
                <button class="btn btn-primary ktb-oqi" onclick="kitobOch(${k.id})">
                    📖 ${davom ? `${k.progress.sahifa}-sahifadan davom etish` : 'O\'qish'}</button>
            </div>
        </article>`;
    }

    function davomKarta(k) {
        return `<div class="ktb-davom" onclick="kitobOch(${k.id})" role="button">
            <div class="ktb-davom-ikon">📖</div>
            <div class="ktb-davom-mat">
                <div class="ktb-davom-nom">${k.sinf ? `${k.sinf}-sinf ` : ''}${esc(k.nom)}</div>
                <div class="ktb-davom-meta">${k.progress.sahifa} / ${k.progress.jami} sahifa · ${Math.round(k.progress.foiz)}%</div>
                <div class="ktb-prog-bar"><i style="width:${Math.min(100, k.progress.foiz)}%"></i></div>
            </div>
            <button class="btn btn-primary btn-small ktb-davom-btn">Davom ettirish</button>
        </div>`;
    }

    /* ─────────────────────────── sahifalar ─────────────────────────── */

    async function kitoblarYukla() {
        const fanIdish = document.getElementById('ktb-fanlar');
        const davomIdish = document.getElementById('ktb-davom');
        fanIdish.innerHTML = '<div class="skeleton-loader"></div>';
        try {
            const [f, d] = await Promise.all([json('/api/kitoblar/fanlar'), json('/api/kitoblar/davom')]);
            fanIdish.innerHTML = f.fanlar.map(x => `
                <button class="ktb-fan" onclick="kitobFanOch('${x.kod}')">
                    <span class="ktb-fan-ikon">${x.ikonka}</span>
                    <span class="ktb-fan-nom">${esc(x.nom)}</span>
                    <span class="ktb-fan-soni">${x.kitoblar ? `${x.kitoblar} ta kitob` : 'Kitob hali yuklanmagan'}</span>
                </button>`).join('');
            const bor = d.kitoblar.length > 0;
            document.getElementById('ktb-davom-sarlavha').hidden = !bor;
            davomIdish.innerHTML = bor ? d.kitoblar.map(davomKarta).join('') : '';
        } catch (e) {
            fanIdish.innerHTML = `<div class="empty-state">${esc(xatoMatni(e))}</div>`;
        }
    }

    async function kitobFanOch(kod) {
        KTB.fan = kod;
        navigate('kitob-fan');
    }

    async function fanYukla() {
        const kod = KTB.fan;
        const idish = document.getElementById('ktb-sinflar');
        const sarlavha = document.getElementById('ktb-fan-sarlavha');
        if (!kod) { navigate('kitoblar', false); return; }
        idish.innerHTML = '<div class="skeleton-loader"></div>';
        try {
            const d = await json(`/api/kitoblar/fanlar/${encodeURIComponent(kod)}`);
            sarlavha.textContent = `${d.fan.ikonka} ${d.fan.nom}`;
            if (!d.sinflar.length) {
                idish.innerHTML = '<div class="empty-state"><div class="empty-emoji">📚</div>Kitob hali yuklanmagan</div>';
                return;
            }
            idish.innerHTML = `<div class="ktb-sinf-tab" role="tablist">${d.sinflar.map(s =>
                `<button class="ktb-chip" data-sinf="${s.sinf ?? 'x'}" onclick="kitobSinfgaO('${s.sinf ?? 'x'}')">${s.sinf ? `${s.sinf}-sinf` : 'Boshqa'}</button>`).join('')}</div>`
                + d.sinflar.map(s => `
                <section class="ktb-sinf" id="ktb-sinf-${s.sinf ?? 'x'}">
                    <h3 class="ktb-sinf-nom">${s.sinf ? `${s.sinf}-sinf` : 'Boshqa'}</h3>
                    <div class="ktb-royxat">${s.kitoblar.map(kitobKarta).join('')}</div>
                </section>`).join('');
            muqovalarniYukla(idish);
        } catch (e) {
            idish.innerHTML = `<div class="empty-state">${esc(xatoMatni(e))}</div>`;
        }
    }

    function kitobSinfgaO(s) {
        const el = document.getElementById(`ktb-sinf-${s}`);
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    /* ─────────────────────────── READER ─────────────────────────── */

    async function kitobOch(id) {
        haptic('light');
        const r = document.getElementById('ktb-reader');
        const ekran = document.getElementById('ktb-sahifalar');
        if (KTB.oquvchi) await readerYop(true);
        ekran.innerHTML = '<div class="ktb-yuk"><div class="skeleton-loader"></div><div>Kitob ochilmoqda…</div></div>';
        document.getElementById('ktb-r-nom').textContent = '';
        document.getElementById('ktb-r-hisob').textContent = '';
        r.hidden = false;
        document.body.classList.add('ktb-reader-ochiq');
        backTugma(true);

        const o = KTB.oquvchi = {
            id, sessiya: null, sahifa: 1, jami: 0, zoom: 1, rasmlar: new Map(),
            navbat: new Set(), progTaymer: null, oxirgiYuborilgan: 0, yopildi: false,
            tayyor: false, kuzatuvchi: null,
        };
        try {
            const s = await json(`/api/kitoblar/${id}/sessiya`, { method: 'POST' });
            if (o.yopildi) return;
            o.sessiya = s;
            o.jami = s.sahifalar;
            o.toliq_jami = s.sahifalar;
            o.namuna = !!s.namuna;
            o.namuna_sahifa = s.namuna_sahifa || 4;
            if (o.namuna) o.jami = Math.min(o.jami, o.namuna_sahifa);
            document.getElementById('ktb-r-nom').textContent = `${s.sinf ? `${s.sinf}-sinf ` : ''}${s.nom}`;
            joylarniQur(o);
            if (o.namuna) qulfKartaQo(o);
            o.tayyor = true;
            sahifagaO(s.boshlash || 1, false);
            if ((s.boshlash || 1) > 1) toast(`${s.boshlash}-sahifadan davom etyapsiz`);
        } catch (e) {
            console.error('kitob ochilmadi:', e);
            ekran.innerHTML = `<div class="empty-state ktb-xato">${esc(xatoMatni(e))}
                <button class="btn btn-ghost btn-small" onclick="kitobOch(${id})">🔄 Qayta urinish</button></div>`;
        }
    }

    async function chiptaYangila(o) {
        const s = await json(`/api/kitoblar/${o.id}/sessiya`, { method: 'POST' });
        // Admin PDF ni almashtirgan bo'lsa yangi chipta BOSHQA versiyaga — sahifalar soni va
        // nisbatlari boshqa bo'lishi mumkin: kitob joriy betdan qayta ochiladi.
        if (s.chipta.split('.')[2] !== o.sessiya.chipta.split('.')[2]) {
            progressYubor(o, true).then(() => kitobOch(o.id));
            throw new Error('kitob fayli yangilandi');
        }
        o.sessiya.chipta = s.chipta;
        o.sessiya.tugash = s.tugash;
    }

    /* Bitta sahifa rasmi: Telegram imzosi + chipta sarlavhada, javob — blob (doimiy URL yo'q). */
    async function sahifaOl(o, n, kenglik, urinish = 0) {
        if (o.sessiya.tugash - Date.now() / 1000 < 30) await chiptaYangila(o);
        const r = await fetch(`/api/kitoblar/${o.id}/sahifa/${n}?w=${kenglik}`, {
            headers: authSarlavha({ 'X-Kitob-Chipta': o.sessiya.chipta }), cache: 'no-store',
        });
        if (r.status === 403 && urinish < 1) { await chiptaYangila(o); return sahifaOl(o, n, kenglik, urinish + 1); }
        if (r.status === 429 && urinish < 3) {
            await new Promise(ok => setTimeout(ok, 1500 * (urinish + 1)));
            return sahifaOl(o, n, kenglik, urinish + 1);
        }
        if (!r.ok) { const x = new Error(`HTTP ${r.status}`); x.status = r.status; throw x; }
        return r.blob();
    }

    function kerakliKenglik(o, el) {
        // Telefon ekranida tiniq matn: CSS kenglik × DPR (2 gacha), zoom bilan birga o'sadi
        const w = el.clientWidth * Math.min(window.devicePixelRatio || 1, 2);
        const pog = o.sessiya.kengliklar;
        return pog.find(k => w <= k) || pog[pog.length - 1];
    }

    function joylarniQur(o) {
        const ekran = document.getElementById('ktb-sahifalar');
        const parcha = document.createDocumentFragment();
        for (let i = 1; i <= o.jami; i++) {
            const d = document.createElement('div');
            d.className = 'ktb-bet';
            d.dataset.bet = i;
            d.style.aspectRatio = `1 / ${o.sessiya.nisbatlar[i - 1] || 1.414}`;
            d.innerHTML = `<div class="ktb-bet-raqam">${i}</div>`;
            parcha.appendChild(d);
        }
        ekran.innerHTML = '';
        ekran.appendChild(parcha);
        zoomQoy(o.zoom, false);
        o.kuzatuvchi = new IntersectionObserver((yozuvlar) => {
            yozuvlar.forEach(y => {
                const n = +y.target.dataset.bet;
                if (y.isIntersecting) o.navbat.add(n); else o.navbat.delete(n);
            });
            korinishniYangila(o);
        }, { root: ekran, threshold: [0, 0.25, 0.5, 0.75] });
        ekran.querySelectorAll('.ktb-bet').forEach(el => o.kuzatuvchi.observe(el));
        hisobYoz(o);
    }

    /* Bepul namuna tugagach: qulf kartasi + «Premiumni ochish». */
    function qulfKartaQo(o) {
        const ekran = document.getElementById('ktb-sahifalar');
        if (!ekran || ekran.querySelector('.ktb-qulf')) return;
        const d = document.createElement('div');
        d.className = 'ktb-qulf';
        d.style.cssText = 'padding:30px 20px;text-align:center;background:var(--c-surface,#fff);border:1px solid var(--c-border,#e6e8f0);border-radius:16px;margin:14px 6px 48px;';
        d.innerHTML =
            '<div style="font-size:44px">🔒</div>' +
            '<div style="font-weight:800;font-size:19px;margin-top:8px">Namuna tugadi</div>' +
            '<div style="color:#667;font-size:14px;margin:10px 0 18px;line-height:1.55">' + 'Bu qo\u2018llanmaning to\u2018liq <b>' + (o.toliq_jami || '') + '</b> betini ' + 'Premium a\u2019zolar to\u2018liq o\u2018qiydi. Namuna sifatida dastlabki ' + (o.namuna_sahifa || 4) + ' bet ochiq.</div>' +
            '<a class="btn btn-primary btn-full" href="https://t.me/uzzehnadmin1" target="_blank" '+ 'style="display:block">💎 Premiumni ochish</a>';
        ekran.appendChild(d);
    }

    function joriyBet(o) {
        // Ekranning yuqori 40% chizig'idan o'tayotgan bet — joriy
        const ekran = document.getElementById('ktb-sahifalar');
        const chiziq = ekran.scrollTop + ekran.clientHeight * 0.4;
        for (const n of o.navbat) {
            const el = ekran.children[n - 1];
            if (el && el.offsetTop <= chiziq && el.offsetTop + el.offsetHeight > chiziq) return n;
        }
        return o.sahifa;
    }

    function korinishniYangila(o) {
        if (!o.tayyor || o.yopildi) return;
        const ekran = document.getElementById('ktb-sahifalar');
        const bet = joriyBet(o);
        if (bet !== o.sahifa) {
            o.sahifa = bet;
            hisobYoz(o);
            progressRejala(o);
        }
        const kerak = new Set();
        const asos = o.navbat.size ? [...o.navbat] : [o.sahifa];
        for (const n of asos) for (let i = n - OLDINDAN; i <= n + OLDINDAN; i++) {
            if (i >= 1 && i <= o.jami) kerak.add(i);
        }
        kerak.forEach(n => betChiz(o, n));
        // Xotira: uzoqdagi sahifa rasmlari bo'shatiladi (200+ betlik kitob ham RAMga to'lmaydi)
        if (o.rasmlar.size > MAKS_RASM) {
            [...o.rasmlar.keys()].filter(n => !kerak.has(n))
                .sort((a, b) => Math.abs(b - o.sahifa) - Math.abs(a - o.sahifa))
                .slice(0, o.rasmlar.size - MAKS_RASM)
                .forEach(n => betBoshat(o, n, ekran));
        }
    }

    function betBoshat(o, n, ekran) {
        const z = o.rasmlar.get(n);
        if (z && z.url) URL.revokeObjectURL(z.url);
        const el = ekran.children[n - 1];
        if (el) { el.querySelector('img')?.remove(); el.classList.remove('chizilgan'); }
        o.rasmlar.delete(n);
    }

    async function betChiz(o, n) {
        const ekran = document.getElementById('ktb-sahifalar');
        const el = ekran.children[n - 1];
        if (!el) return;
        const kenglik = kerakliKenglik(o, el);
        const mavjud = o.rasmlar.get(n);
        if (mavjud && mavjud.kenglik >= kenglik) return;          // yetarlicha tiniq yoki yuklanmoqda
        const yozuv = { kenglik, url: null };
        o.rasmlar.set(n, yozuv);
        try {
            const blob = await sahifaOl(o, n, kenglik);
            if (o.rasmlar.get(n) !== yozuv || o.yopildi) return;
            yozuv.url = URL.createObjectURL(blob);
            const img = new Image();
            img.alt = `${n}-sahifa`;
            img.draggable = false;
            img.src = yozuv.url;
            await img.decode().catch(() => {});
            if (o.rasmlar.get(n) !== yozuv) { URL.revokeObjectURL(yozuv.url); return; }
            const eski = el.querySelector('img');
            el.insertBefore(img, el.firstChild);
            if (eski) { URL.revokeObjectURL(eski.src); eski.remove(); }   // past sifatli nusxa almashtirildi
            el.classList.add('chizilgan');
        } catch (e) {
            if (o.rasmlar.get(n) === yozuv) {
                if (mavjud && mavjud.url) o.rasmlar.set(n, mavjud); else o.rasmlar.delete(n);
            }
            console.error('sahifa olinmadi:', n, e);
        }
    }

    function hisobYoz(o) {
        document.getElementById('ktb-r-hisob').textContent = `${o.sahifa} / ${o.jami}`;
        document.getElementById('ktb-r-oldingi').disabled = o.sahifa <= 1;
        document.getElementById('ktb-r-keyingi').disabled = o.sahifa >= o.jami;
    }

    function sahifagaO(n, silliq = true) {
        const o = KTB.oquvchi;
        if (!o || !o.jami) return;
        n = Math.max(1, Math.min(o.jami, n));
        const ekran = document.getElementById('ktb-sahifalar');
        const el = ekran.children[n - 1];
        if (!el) return;
        ekran.scrollTo({ top: el.offsetTop - 8, behavior: silliq ? 'smooth' : 'auto' });
        o.sahifa = n;
        hisobYoz(o);
        progressRejala(o);
        setTimeout(() => korinishniYangila(o), silliq ? 350 : 30);
    }

    function zoomQoy(z, saqla = true) {
        const o = KTB.oquvchi;
        if (!o) return;
        const ekran = document.getElementById('ktb-sahifalar');
        const eski = o.zoom;
        o.zoom = Math.max(ZOOM_MIN, Math.min(ZOOM_MAKS, Math.round(z * 100) / 100));
        // Joriy betdagi nisbiy o'rinni saqlab qolamiz
        const nisbiy = ekran.scrollHeight ? ekran.scrollTop / ekran.scrollHeight : 0;
        ekran.style.setProperty('--ktb-zoom', o.zoom);
        document.getElementById('ktb-r-zoom').textContent = `${Math.round(o.zoom * 100)}%`;
        if (saqla && eski !== o.zoom) {
            ekran.scrollTop = nisbiy * ekran.scrollHeight;
            clearTimeout(o.zoomTaymer);
            o.zoomTaymer = setTimeout(() => korinishniYangila(o), 220);
        }
    }

    function pinchUlash() {
        const ekran = document.getElementById('ktb-sahifalar');
        let bosh = 0, boshZoom = 1;
        const masofa = (t) => Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
        ekran.addEventListener('touchstart', (e) => {
            if (e.touches.length === 2 && KTB.oquvchi) { bosh = masofa(e.touches); boshZoom = KTB.oquvchi.zoom; }
        }, { passive: true });
        ekran.addEventListener('touchmove', (e) => {
            if (e.touches.length === 2 && bosh) {
                e.preventDefault();
                zoomQoy(boshZoom * masofa(e.touches) / bosh);
            }
        }, { passive: false });
        ekran.addEventListener('touchend', (e) => { if (e.touches.length < 2) bosh = 0; }, { passive: true });
        ekran.addEventListener('scroll', () => {
            const o = KTB.oquvchi;
            if (!o || !o.tayyor) return;
            cancelAnimationFrame(o.skrollKadr);
            o.skrollKadr = requestAnimationFrame(() => korinishniYangila(o));
        }, { passive: true });
        // Kontekst menyu ("Rasmni saqlash") va sudrab olish o'chiriladi — oddiy nusxa yo'lini yopadi
        const r = document.getElementById('ktb-reader');
        r.addEventListener('contextmenu', (e) => e.preventDefault());
        r.addEventListener('dragstart', (e) => e.preventDefault());
    }

    /* ─────────── progress: debounce + chiqishda yakuniy yozuv ─────────── */

    function progressRejala(o) {
        clearTimeout(o.progTaymer);
        o.progTaymer = setTimeout(() => progressYubor(o, false), PROGRESS_KECHIKISH);
    }

    function progressYubor(o, yakuniy) {
        clearTimeout(o.progTaymer);
        if (!o || !o.jami || o.sahifa === o.oxirgiYuborilgan && !yakuniy) return Promise.resolve();
        o.oxirgiYuborilgan = o.sahifa;
        return fetch(`/api/kitoblar/${o.id}/progress`, {
            method: 'PUT', keepalive: true,
            headers: authSarlavha({ 'Content-Type': 'application/json' }),
            body: JSON.stringify({ sahifa: o.sahifa, yakuniy }),
        }).catch(() => {});
    }

    document.addEventListener('visibilitychange', () => {
        if (document.visibilityState === 'hidden' && KTB.oquvchi) progressYubor(KTB.oquvchi, true);
    });

    async function readerYop(jim = false) {
        const o = KTB.oquvchi;
        if (!o) return;
        o.yopildi = true;
        KTB.oquvchi = null;
        await progressYubor(o, true);
        if (o.kuzatuvchi) o.kuzatuvchi.disconnect();
        const ekran = document.getElementById('ktb-sahifalar');
        [...o.rasmlar.keys()].forEach(n => betBoshat(o, n, ekran));
        ekran.innerHTML = '';
        if (jim) return;
        document.getElementById('ktb-reader').hidden = true;
        document.body.classList.remove('ktb-reader-ochiq');
        backTugma(false);
        // Ro'yxatdagi progress yangilansin
        const yuk = SAHIFA_YUKLOVCHI[window.__ktbSahifa || ''];
        if (yuk) yuk();
    }

    /* Telegram BackButton: reader ochiq bo'lganda — readerni yopadi. */
    function backBosildi() { readerYop(); }
    function backTugma(korsat) {
        const tg = window.Telegram?.WebApp;
        if (!tg || !tg.BackButton) return;
        try {
            if (korsat) { tg.BackButton.onClick(backBosildi); tg.BackButton.show(); }
            else { tg.BackButton.offClick(backBosildi); tg.BackButton.hide(); }
            // O'qish paytida pastga surish Mini App ni yopib yubormasin (Bot API 7.7+)
            if (korsat && tg.disableVerticalSwipes) tg.disableVerticalSwipes();
            if (!korsat && tg.enableVerticalSwipes) tg.enableVerticalSwipes();
        } catch (e) {}
    }

    /* ─────────────────────────── ADMIN ─────────────────────────── */

    async function kitobAdminYukla() {
        const idish = document.getElementById('ktb-adm-royxat');
        if (!idish) return;
        idish.innerHTML = '<div class="skeleton-loader"></div>';
        try {
            const d = await json('/api/kitoblar/admin/royxat');
            const fanSel = document.getElementById('ktb-adm-fan');
            if (fanSel && !fanSel.options.length) {
                fanSel.innerHTML = d.fanlar.map(f => `<option value="${f.kod}">${esc(f.nom)}</option>`).join('');
            }
            idish.innerHTML = d.kitoblar.length ? d.kitoblar.map(k => `
                <div class="ktb-adm-qator" data-id="${k.id}">
                    <div class="ktb-adm-mat">
                        <b>${esc(k.nom)}</b>${k.test ? ' <span class="ktb-teg">TEST</span>' : ''}
                        <div class="ktb-meta">#${k.id} · ${esc(k.fan.nom)}${k.sinf ? ` · ${k.sinf}-sinf` : ''} · ${k.sahifalar} bet · tartib ${k.tartib}</div>
                    </div>
                    <span class="ktb-holat ktb-holat-${k.holat}">${k.holat === 'published' ? 'Nashrda' : k.holat === 'draft' ? 'Qoralama' : 'Arxiv'}</span>
                    <div class="ktb-adm-amal">
                        <button class="btn btn-ghost btn-small" onclick="kitobAdmHolat(${k.id}, '${k.holat === 'published' ? 'draft' : 'published'}')">
                            ${k.holat === 'published' ? 'Qoralamaga' : 'Nashr qilish'}</button>
                        <label class="btn btn-ghost btn-small">PDF almashtirish
                            <input type="file" accept="application/pdf" hidden onchange="kitobAdmPdf(${k.id}, this)"></label>
                        <button class="btn btn-ghost btn-small" onclick="kitobOch(${k.id})">Ko'rish</button>
                    </div>
                </div>`).join('') : '<div class="empty-state">Hali kitob yo\'q</div>';
        } catch (e) {
            idish.innerHTML = `<div class="empty-state">${esc(xatoMatni(e))}</div>`;
        }
    }

    async function kitobAdmQosh(forma) {
        const tugma = forma.querySelector('button[type=submit]');
        tugma.disabled = true;
        tugma.textContent = 'Yuklanmoqda…';
        try {
            const fd = new FormData(forma);
            if (!fd.get('sinf')) fd.delete('sinf');
            const m = fd.get('muqova');
            if (m && !m.size) fd.delete('muqova');
            await json('/api/kitoblar/admin/kitob', { method: 'POST', body: fd });
            toast('Kitob qo\'shildi');
            forma.reset();
            kitobAdminYukla();
        } catch (e) {
            toast(e.message || 'Yuklanmadi', 'error');
        } finally {
            tugma.disabled = false;
            tugma.textContent = '➕ Kitob qo\'shish';
        }
        return false;
    }

    async function kitobAdmHolat(id, holat) {
        try {
            await json(`/api/kitoblar/admin/${id}`, {
                method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ holat }) });
            toast(holat === 'published' ? 'Nashr qilindi' : 'Qoralamaga o\'tdi');
            kitobAdminYukla();
        } catch (e) { toast(e.message, 'error'); }
    }

    async function kitobAdmPdf(id, input) {
        const f = input.files && input.files[0];
        if (!f) return;
        const fd = new FormData();
        fd.append('pdf', f);
        try {
            const r = await json(`/api/kitoblar/admin/${id}/pdf`, { method: 'POST', body: fd });
            toast(`PDF ${r.versiya}-versiya saqlandi (eskisi arxivda)`);
            kitobAdminYukla();
        } catch (e) { toast(e.message, 'error'); }
        input.value = '';
    }

    /* ─────────────────────────── ulash ─────────────────────────── */

    const SAHIFA_YUKLOVCHI = { kitoblar: kitoblarYukla, 'kitob-fan': fanYukla };

    function ulash() {
        if (typeof YUKLOVCHILAR === 'object') {
            Object.entries(SAHIFA_YUKLOVCHI).forEach(([k, f]) => {
                YUKLOVCHILAR[k] = () => { window.__ktbSahifa = k; return f(); };
            });
        }
        pinchUlash();
        document.getElementById('ktb-r-orqaga').onclick = () => readerYop();
        document.getElementById('ktb-r-oldingi').onclick = () => sahifagaO((KTB.oquvchi?.sahifa || 1) - 1);
        document.getElementById('ktb-r-keyingi').onclick = () => sahifagaO((KTB.oquvchi?.sahifa || 1) + 1);
        document.getElementById('ktb-r-kichik').onclick = () => KTB.oquvchi && zoomQoy(KTB.oquvchi.zoom - 0.25);
        document.getElementById('ktb-r-katta').onclick = () => KTB.oquvchi && zoomQoy(KTB.oquvchi.zoom + 0.25);
        document.getElementById('ktb-r-zoom').onclick = () => KTB.oquvchi && zoomQoy(1);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ulash);
    else ulash();

    Object.assign(window, {
        kitobFanOch, kitobOch, kitobSinfgaO, kitobAdminYukla, kitobAdmQosh, kitobAdmHolat, kitobAdmPdf,
        kitobReaderYop: readerYop, kitobSahifagaO: sahifagaO,
    });
})();
