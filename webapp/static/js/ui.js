/* =====================================================================
   UZZEHN Mini App 2.0 — o'quvchi ekranlari va komponentlar (PROMPT 6)

   Bu fayl KO'RSATADI, hisoblamaydi. Holat, fan, premium, ball — hammasi
   serverdan (`/api/ui/*`) keladi; mijoz ularni yubormaydi. Test oqimi
   (`journey.js`) va admin bo'limlari (`app.js`) o'z joyida qoladi.

   Komponentlar — oddiy funksiyalar, HTML satr qaytaradi:
     PageHeader · SubjectChip · ContinueCard · ProgressBar · ProgressRing
     TopicRow · StatusBadge · EmptyState · LoadingState · ErrorState ·
     ResultCard · Button
   Har sahifa shu funksiyalardan yig'iladi — CSS ham, belgilash ham
   takrorlanmaydi.
   ===================================================================== */

/* ───────────────────────── ikonkalar (SVG) ─────────────────────────
 * Emoji o'rniga bir xil qalinlikdagi chiziqli ikonkalar. Kutubxona
 * ulanmaydi: kerakli 20 ta yo'l shu yerda (Lucide uslubi, 24×24). */
const U_ICON = {
    home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
    book: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
    repeat: '<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>',
    chart: '<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/>',
    back: '<path d="M15 18l-6-6 6-6"/>',
    chev: '<path d="M9 18l6-6-6-6"/>',
    down: '<path d="M6 9l6 6 6-6"/>',
    play: '<path d="M7 4v16l13-8z"/>',
    video: '<rect x="2" y="5" width="14" height="14" rx="2"/><path d="M16 10l6-3v10l-6-3"/>',
    theory: '<path d="M2 4h7a3 3 0 0 1 3 3v14a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v14a2 2 0 0 1 2-2h8z"/>',
    test: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    x: '<path d="M18 6 6 18M6 6l12 12"/>',
    lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
    star: '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
    chat: '<path d="M21 12a8 8 0 0 1-11.7 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    trophy: '<path d="M8 21h8M12 17v4M7 4h10v4a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    moon: '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>',
    shield: '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/>',
    list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    zoom: '<circle cx="11" cy="11" r="7"/><path d="m21 21-5-5M11 8v6M8 11h6"/>',
};

function uIcon(nom, cls = '') {
    return `<svg class="u-icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${U_ICON[nom] || ''}</svg>`;
}

function uEsc(s) {
    return String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#039;');
}

/* ───────────────────────── holat ───────────────────────── */

const U = {
    bolim: null,         // O'rganish ichida ochiq bo'lim (orqaga qaytganda saqlanadi)
    mavzuId: null,       // ochiq mavzu ekrani
    readerId: null,      // nazariya o'quvchisi ochilgan mavzu
    premiumSabab: null,  // Premium sahifasiga nima olib keldi (video / nazariya)
    videoOch: false,     // mavzu ekrani chizilgach video ochilsinmi
    home: null,          // oxirgi /api/ui/home javobi
    mavzular: null,      // /api/ui/mavzular keshi (fan almashganda tozalanadi)
    mavzu: null,         // ochiq mavzu ekrani
    reviewTab: 'takror',
    natijaDavr: 'bugun',
};
window.U = U;

function uRoot(id) { return document.getElementById(id); }

function uSet(id, html) {
    const el = uRoot(id);
    if (!el) return null;
    el.innerHTML = html;
    if (window.renderMath) renderMath(el);
    return el;
}

/* UI hodisasi — javobni kutmaydi, xato o'quvchiga ko'rinmaydi. */
function uHodisa(nom, topicId) {
    try {
        api('/api/ui/hodisa', {
            method: 'POST',
            body: JSON.stringify({ nom, topic_id: topicId || null }),
        }).catch(() => {});
    } catch (e) { /* jim */ }
}
window.uHodisa = uHodisa;

/* ───────────────────────── komponentlar ───────────────────────── */

function Button(text, onclick, variant = 'primary', icon = '') {
    return `<button class="u-btn u-btn--${variant} u-btn--full" onclick="${onclick}">
        ${icon ? uIcon(icon, 'u-icon--sm') : ''}<span>${text}</span></button>`;
}

function PageHeader(title, { back = '', caption = '' } = {}) {
    return `<div class="u-pagehead">
        ${back ? `<button class="u-back" onclick="${back}" aria-label="Orqaga">${uIcon('back')}</button>` : ''}
        <div class="u-pagehead__text">
            <h1 class="u-title u-wrap">${title}</h1>
            ${caption ? `<div class="u-small u-wrap">${caption}</div>` : ''}
        </div>
    </div>`;
}

function StatusBadge(kind, text, icon = '') {
    return `<span class="u-badge u-badge--${kind}">${icon ? uIcon(icon, 'u-icon--sm') : ''}<span class="u-badge__text">${text}</span></span>`;
}

function ProgressBar(foiz, { mark = null, success = false, label = '' } = {}) {
    const w = Math.max(0, Math.min(100, Math.round(foiz || 0)));
    return `<div class="u-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100"
                 aria-valuenow="${w}" ${label ? `aria-label="${uEsc(label)}"` : ''}>
        <div class="u-bar__fill ${success ? 'u-bar__fill--success' : ''}" style="width:${w}%"></div>
        ${mark != null ? `<div class="u-bar__mark" style="left:calc(${mark}% - 1px)" title="${mark}%"></div>` : ''}
    </div>`;
}

function ProgressRing(foiz, text, sub = '', success = false) {
    const r = 38, c = 2 * Math.PI * r;
    const w = Math.max(0, Math.min(100, foiz || 0));
    return `<svg class="u-ring" viewBox="0 0 88 88" role="img" aria-label="${uEsc(text)} ${uEsc(sub)}">
        <circle class="u-ring__track" cx="44" cy="44" r="${r}" fill="none" stroke-width="8"/>
        <circle class="u-ring__fill ${success ? 'u-ring__fill--success' : ''}" cx="44" cy="44" r="${r}" fill="none"
            stroke-width="8" stroke-linecap="round" transform="rotate(-90 44 44)"
            stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${(c * (1 - w / 100)).toFixed(1)}"/>
        <text class="u-ring__text" x="44" y="${sub ? 44 : 50}" text-anchor="middle">${uEsc(text)}</text>
        ${sub ? `<text class="u-ring__sub" x="44" y="60" text-anchor="middle">${uEsc(sub)}</text>` : ''}
    </svg>`;
}

function EmptyState(icon, title, text = '', action = '') {
    return `<div class="u-empty">
        <div class="u-empty__icon">${uIcon(icon)}</div>
        <div class="u-empty__title">${title}</div>
        ${text ? `<div class="u-small">${text}</div>` : ''}
        ${action}
    </div>`;
}

function LoadingState(kind = 'page') {
    if (kind === 'list') {
        return '<div aria-busy="true" aria-label="Yuklanmoqda">'
            + '<div class="u-skel u-skel--row"></div>'.repeat(4) + '</div>';
    }
    return `<div aria-busy="true" aria-label="Yuklanmoqda">
        <div class="u-skel u-skel--line" style="width:40%"></div>
        <div class="u-skel u-skel--line" style="width:70%;height:24px;margin-bottom:16px"></div>
        <div class="u-skel u-skel--hero"></div>
        <div class="u-skel u-skel--row"></div>
        <div class="u-skel u-skel--row"></div>
    </div>`;
}

/* Xato ekrani — texnik matn ko'rsatilmaydi (u konsolga yoziladi). */
function ErrorState(retry, e) {
    if (e) console.error('UI xatosi:', e);
    if (e && e.status === 401 && window.TgAuth) {
        return EmptyState('lock', "Sizni tanib bo'lmadi",
            "Mini App'ni botdagi tugma orqali qayta oching.",
            retry ? Button("Qayta urinish", retry, 'secondary') : '');
    }
    return EmptyState('alert', "Bu bo'limni hozir ochib bo'lmadi",
        "Internet aloqasini tekshirib, qayta urinib ko'ring.",
        retry ? Button("Qayta urinish", retry, 'secondary') : '');
}

function TopicRow(t, onclick, { mastery = true } = {}) {
    let badge;
    if (!t.savol_bor) badge = StatusBadge('neutral', 'Nazariya');
    else if (t.holat === 'yopilgan') badge = StatusBadge('success', 'Yopildi', 'check');
    else if (t.holat === 'boshlangan' && t.foiz != null) {
        const kind = mastery ? 'warning' : 'primary';
        badge = StatusBadge(kind, `${t.foiz}%`);
    } else badge = StatusBadge('neutral', 'Yangi');
    return `<button class="u-item" onclick="${onclick}">
        <div class="u-item__main"><div class="u-item__title">${uEsc(t.nom)}</div></div>
        ${badge}${uIcon('chev', 'u-chev u-icon--sm')}
    </button>`;
}

function ResultCard({ togri, jami, foiz, status = '', note = '' }) {
    return `<div class="u-card u-result">
        <div class="u-eyebrow">Natija</div>
        <div class="u-result__score">${togri} / ${jami}</div>
        <div class="u-result__pct">${foiz}%</div>
        ${status ? `<div class="u-result__status">${status}</div>` : ''}
        ${note ? `<div class="u-result__note">${note}</div>` : ''}
    </div>`;
}

/* ───────────────────────── fan tanlovchi ───────────────────────── */

function SubjectChip(fan) {
    const harf = (fan && fan.nom ? fan.nom[0] : '·').toUpperCase();
    return `<button class="u-subject" onclick="uFanVaraq()" aria-label="Fanni almashtirish">
        <span class="u-subject__dot">${uEsc(harf)}</span>
        <span class="u-subject__name" id="user-subject">${uEsc(fan ? fan.nom : '')}</span>
        ${uIcon('down', 'u-icon--sm')}
    </button>`;
}

function uTopbar(h) {
    const ism = (h && h.ism) || '';
    const harf = ism ? ism[0].toUpperCase() : '·';
    return `<div class="u-topbar">
        ${SubjectChip(h && h.fan)}
        <div class="u-topbar__spacer"></div>
        ${h && h.premium ? StatusBadge('premium', 'Premium', 'star') : ''}
        <button class="u-avatar" onclick="navigate('results')" aria-label="Natijalar">${uEsc(harf)}</button>
    </div>`;
}

function uVaraq(html) {
    let bg = uRoot('u-sheet-bg'), sh = uRoot('u-sheet');
    if (!bg) {
        bg = Object.assign(document.createElement('div'), { id: 'u-sheet-bg', className: 'u-sheet-bg' });
        bg.onclick = uVaraqYop;
        sh = Object.assign(document.createElement('div'), { id: 'u-sheet', className: 'u-sheet' });
        sh.setAttribute('role', 'dialog');
        document.body.append(bg, sh);
    }
    sh.innerHTML = '<div class="u-sheet__grip"></div>' + html;
    bg.classList.add('show');
    requestAnimationFrame(() => sh.classList.add('show'));
}

function uVaraqYop() {
    const bg = uRoot('u-sheet-bg'), sh = uRoot('u-sheet');
    if (sh) sh.classList.remove('show');
    if (bg) bg.classList.remove('show');
}
window.uVaraqYop = uVaraqYop;

async function uFanVaraq() {
    haptic('light');
    const fanlar = (U.home && U.home.fanlar) || [];
    if (!fanlar.length) return;
    uVaraq(`
        <div class="u-section" style="margin-bottom:4px">Fanni almashtirish</div>
        <div class="u-caption" style="margin-bottom:12px">Har fanning natijasi alohida saqlanadi.</div>
        <div class="u-list">
            ${fanlar.map(f => `
                <button class="u-item" onclick="uFanTanla(${f.id})" ${f.joriy ? 'aria-current="true"' : ''}>
                    <span class="u-item__lead">${uEsc(f.nom[0])}</span>
                    <div class="u-item__main"><div class="u-item__title">${uEsc(f.nom)}</div></div>
                    ${f.premium ? StatusBadge('premium', 'Premium') : ''}
                    ${f.joriy ? uIcon('check', 'u-icon--sm') : ''}
                </button>`).join('')}
        </div>`);
}
window.uFanVaraq = uFanVaraq;

async function uFanTanla(id) {
    const joriy = (U.home && U.home.fanlar || []).find(f => f.joriy);
    uVaraqYop();
    if (joriy && joriy.id === id) return;
    try {
        await api('/api/ui/fan', { method: 'POST', body: JSON.stringify({ subject_id: id }) });
    } catch (e) {
        toast("Fan almashtirilmadi. Qayta urinib ko'ring.", 'error');
        return;
    }
    U.mavzular = null;
    U.mavzu = null;
    if (window.J) { J.mavzu = null; J.savollar = []; }
    haptic('medium');
    navigate('home');
}
window.uFanTanla = uFanTanla;

/* ───────────────────────── BOSH SAHIFA ───────────────────────── */

async function uHome() {
    const root = uRoot('home-root');
    if (!root) return;
    if (!U.home) root.innerHTML = LoadingState();
    let h;
    try {
        h = await api('/api/ui/home');
    } catch (e) {
        root.innerHTML = ErrorState('uHome()', e);
        return;
    }
    U.home = h;
    root.innerHTML = uTopbar(h) + uHomeBody(h);
    if (window.renderMath) renderMath(root);
    if (!U._homeKorildi) { U._homeKorildi = true; uHodisa('home_view'); }
}
window.uHome = uHome;

function uDavomSarlavha(d) {
    if (d.turi === 'sessiya') return "To'xtagan testingiz";
    if (d.turi === 'takror') return 'Takrorlash vaqti';
    if (d.turi === 'keyingi') return 'Keyingi mavzu';
    if (d.turi === 'qayta') {
        if (d.vaqt === 'bugun') return "Bugun shu mavzuda to'xtagandingiz";
        if (d.vaqt === 'kecha') return "Kecha shu mavzuda to'xtagandingiz";
        return d.vaqt ? `${d.vaqt} shu mavzuda to'xtagandingiz` : "To'xtagan joyingiz";
    }
    return '';
}

function ContinueCard(h) {
    const d = h.davom || {};
    const mastery = h.fan.turi === 'mastery';
    if (d.turi === 'bosh' || !d.topic_id) {
        return `<div class="u-card u-card--hero">
            <div class="u-section">Mavzuni tanlang</div>
            <div class="u-small" style="margin-top:4px">Bo'limlar ro'yxatidan o'zingizga keraklisini oching.</div>
            <div class="u-actions">${Button("Mavzularni ochish", "navBolim('learn')", 'primary', 'book')}</div>
        </div>`;
    }
    let holat = '';
    if (d.foiz != null && d.turi !== 'takror') {
        holat = mastery
            ? `<div class="u-between" style="margin-top:12px">
                   <span class="u-small">Natija: <b class="u-num">${d.foiz}%</b></span>
                   <span class="u-caption">Yopish uchun ${h.progress ? h.progress.chegara : 80}%</span>
               </div>
               <div style="margin-top:8px">${ProgressBar(d.foiz, { mark: h.progress ? h.progress.chegara : 80, label: 'Mavzu natijasi' })}</div>`
            : `<div class="u-small" style="margin-top:8px">Mavzudagi natija: <b class="u-num">${d.foiz}%</b></div>`;
    } else if (d.turi === 'takror') {
        holat = `<div class="u-small" style="margin-top:8px">Esda qolganini tekshiramiz.</div>`;
    } else if (d.turi === 'keyingi') {
        holat = `<div class="u-small" style="margin-top:8px">Hali boshlanmagan.</div>`;
    }
    const tugma = d.turi === 'sessiya' ? 'Davom ettirish' : (d.turi === 'takror' ? 'Takrorlashni boshlash' : 'Davom ettirish');
    return `<div class="u-card u-card--hero">
        <div class="u-caption">${uEsc(uDavomSarlavha(d))}</div>
        <div class="u-section u-wrap" style="margin-top:2px">${uEsc(d.mavzu)}</div>
        ${holat}
        <div class="u-actions">${Button(tugma, `uDavom(${d.topic_id})`, 'primary', 'play')}</div>
    </div>`;
}

function uDavom(topicId) {
    haptic('medium');
    uHodisa('continue_click', topicId);
    uTopic(topicId);
}
window.uDavom = uDavom;

function uHomeBody(h) {
    const fan = h.fan;
    const b = h.bugun || {};
    const yangi = h.davom && h.davom.turi === 'keyingi' && !b.javob;
    let html = `<div style="margin:8px 0 16px">
        <div class="u-eyebrow">${uEsc(fan.nom)}</div>
        <h1 class="u-title">${yangi ? 'Boshlaymiz' : 'Bugun davom etamiz'}</h1>
    </div>`;

    html += ContinueCard(h);

    // Asosiy ko'rsatkich — fan turiga qarab.
    if (fan.turi === 'daily') {
        const norma = b.norma || 100;
        const bajarildi = (b.javob || 0) >= norma;
        html += `<div class="u-card" style="margin-top:12px">
            <div class="u-between">
                <span class="u-section">Bugungi savollar</span>
                ${bajarildi ? StatusBadge('success', 'Bajarildi', 'check') : ''}
            </div>
            <div class="u-metric" style="margin-top:8px">${b.javob || 0} <span class="u-muted" style="font-size:20px">/ ${norma}</span></div>
            <div style="margin-top:12px">${ProgressBar(100 * (b.javob || 0) / norma, { success: bajarildi, label: 'Kunlik maqsad' })}</div>
            <div class="u-caption" style="margin-top:8px">${bajarildi
                ? "Kunlik maqsad bajarildi. Xohlasangiz davom eting."
                : `Kunlik maqsad — ${norma} ta savol.`}</div>
        </div>`;
    } else if (h.progress) {
        const p = h.progress;
        html += `<div class="u-card" style="margin-top:12px">
            <div class="u-row">
                ${ProgressRing(p.foiz, `${p.foiz}%`, '', p.foiz >= 100)}
                <div class="u-row__main">
                    <div class="u-section">O'zlashtirish</div>
                    <div class="u-small"><b class="u-num">${p.yopilgan}</b> / ${p.jami} mavzu yopildi</div>
                    <div class="u-caption" style="margin-top:4px">Mavzu testda ${p.chegara}% natija bilan yopiladi.</div>
                </div>
            </div>
        </div>`;
    }

    // Bepul chegara — faqat bepul o'quvchida, sokin qator.
    if (b.bepul_limit) {
        html += `<div class="u-card u-card--flat" style="margin-top:12px">
            <div class="u-between">
                <span class="u-small">Bugungi bepul savollar</span>
                <b class="u-num">${b.bepul_qolgan} / ${b.bepul_limit}</b>
            </div>
            <div class="u-caption" style="margin-top:2px">${b.bepul_qolgan > 0 ? 'qoldi' : 'Ertaga yana ochiladi.'}</div>
        </div>`;
    }

    // E'tibor: takror.
    const tk = h.takror || {};
    if (tk.bugun) {
        html += `<div class="u-card u-card--attention" style="margin-top:12px">
            <div class="u-section">Bugun ${tk.bugun} ta takrorlash bor</div>
            <div class="u-small" style="margin-top:4px">${tk.savol_soni ? `Har biri ${tk.savol_soni} ta qisqa savol. ` : ''}Mustahkamlab olamiz.</div>
            <div class="u-actions">${Button('Takrorlashni ochish', "navBolim('review')", 'secondary', 'repeat')}</div>
        </div>`;
    }

    // Tezkor bo'limlar.
    const xato = (h.xatolar && h.xatolar.jami) || 0;
    html += `<div class="u-actions u-actions--3" style="margin-top:16px">
        <button class="u-tile" onclick="navBolim('learn')">${uIcon('book')}<span>Mavzular</span></button>
        <button class="u-tile" onclick="uReviewTab('takror')">${uIcon('repeat')}<span>Takrorlash${tk.bugun ? ` · ${tk.bugun}` : ''}</span></button>
        <button class="u-tile" onclick="uReviewTab('xato')">${uIcon('target')}<span>Xatolar${xato ? ` · ${xato}` : ''}</span></button>
    </div>`;
    return html;
}

/* ───────────────────────── O'RGANISH ───────────────────────── */

async function uLearn(bolimNo = null) {
    const root = uRoot('learn-root');
    if (!root) return;
    if (!U.mavzular) {
        root.innerHTML = PageHeader("O'rganish") + LoadingState('list');
        try {
            U.mavzular = await api('/api/ui/mavzular');
        } catch (e) {
            root.innerHTML = PageHeader("O'rganish") + ErrorState('uLearn()', e);
            return;
        }
    }
    const m = U.mavzular;
    const mastery = m.fan.turi === 'mastery';
    U.bolim = bolimNo;
    if (bolimNo != null) {
        const b = m.bolimlar.find(x => x.no === bolimNo);
        if (!b) return uLearn();
        root.innerHTML = PageHeader(uEsc(b.nom), {
            back: 'uLearn(null)',
            caption: mastery ? `${b.yopilgan} / ${b.jami} mavzu yopildi` : `${b.jami} ta mavzu`,
        }) + `<div class="u-list">${b.mavzular.map(t =>
            TopicRow(t, `uTopic(${t.id})`, { mastery })).join('')}</div>`;
        window.scrollTo(0, 0);
        return;
    }
    if (!m.bolimlar.length) {
        root.innerHTML = PageHeader("O'rganish", { caption: uEsc(m.fan.nom) })
            + EmptyState('book', "Bu fanda mavzular hali joylanmagan", "Boshqa fanni tanlab ko'ring.",
                Button('Fanni almashtirish', 'uFanVaraq()', 'secondary'));
        return;
    }
    let html = PageHeader("O'rganish", { caption: uEsc(m.fan.nom) });
    let joriySinf = undefined;
    let ochiq = false;
    m.bolimlar.forEach(b => {
        if (!mastery && b.sinf != null && b.sinf !== joriySinf) {
            if (ochiq) html += '</div>';
            html += `<div class="u-eyebrow u-group-title">${b.sinf}-sinf</div><div class="u-list">`;
            joriySinf = b.sinf; ochiq = true;
        } else if (!ochiq) {
            html += '<div class="u-list">'; ochiq = true;
        }
        const lead = !mastery && b.sinf != null ? b.sinf : b.no;
        const meta = mastery ? `${b.yopilgan} / ${b.jami} yopildi` : `${b.jami} ta mavzu`;
        html += `<button class="u-item" onclick="uLearn(${b.no})">
            <span class="u-item__lead">${lead}</span>
            <div class="u-item__main">
                <div class="u-item__title">${uEsc(b.nom)}</div>
                <div class="u-item__meta">${meta}</div>
            </div>${uIcon('chev', 'u-chev u-icon--sm')}
        </button>`;
    });
    if (ochiq) html += '</div>';
    root.innerHTML = html;
}
window.uLearn = uLearn;

/* ───────────────────────── MAVZU ───────────────────────── */

function uTopic(id) {
    U.mavzuId = id;
    if (SAHIFA === 'topic') return uTopicChiz(id);
    navigate('topic');
}
window.uTopic = uTopic;

async function uTopicChiz(id) {
    const root = uRoot('topic-root');
    if (!id) { root.innerHTML = PageHeader('Mavzu', { back: 'orqaga()' }); return; }
    root.innerHTML = LoadingState();
    let t;
    try {
        t = await api(`/api/ui/mavzu/${id}`);
    } catch (e) {
        root.innerHTML = PageHeader('Mavzu', { back: 'orqaga()' })
            + (e.status === 404
                ? EmptyState('book', 'Mavzu topilmadi', "Fan almashgan bo'lishi mumkin.", Button("Mavzular", "navBolim('learn')", 'secondary'))
                : ErrorState(`uTopic(${id})`, e));
        return;
    }
    U.mavzu = t;
    uHodisa('topic_open', t.id);
    const mastery = t.fan_turi === 'mastery';

    let holat;
    if (t.holat === 'yopilgan') {
        holat = StatusBadge('success', "Mavzu o'zlashtirildi", 'check');
    } else if (t.foiz != null) {
        holat = mastery
            ? `<div class="u-between"><span class="u-small">Natija: <b class="u-num">${t.foiz}%</b></span>
               <span class="u-caption">Yopish uchun ${t.chegara}%</span></div>
               <div style="margin-top:8px">${ProgressBar(t.foiz, { mark: t.chegara, label: 'Mavzu natijasi' })}</div>`
            : `<span class="u-small">Oldingi natija: <b class="u-num">${t.foiz}%</b></span>`;
    } else {
        holat = StatusBadge('neutral', 'Yangi mavzu');
    }

    const qatorlar = [];
    if (t.video_bor) {
        qatorlar.push(uResursQator('video', 'Video dars', t.premium ? 'Botga yuboriladi yoki shu yerda ochiladi' : 'Premium', t.premium ? 'uVideo()' : "uPremium('video')", !t.premium));
    }
    if (t.nazariya_bor) {
        qatorlar.push(uResursQator('theory', 'Nazariya', t.premium ? "Barcha betlar ketma-ket" : 'Premium', t.premium ? `uReader(${t.id})` : "uPremium('nazariya')", !t.premium));
    }

    let asosiy = '';
    if (t.savol_soni > 0) {
        asosiy = Button(t.holat === 'yangi' ? 'Testni boshlash' : 'Testni ishlash', `uTest(${t.id})`, 'primary', 'test');
    }

    let html = PageHeader(uEsc(t.nom), { back: 'orqaga()', caption: uEsc(t.bolim) });
    html += `<div class="u-card">${holat}</div>`;
    if (qatorlar.length) {
        html += `<div class="u-sec"><div class="u-list">${qatorlar.join('')}</div></div>`;
    }
    html += `<div id="u-video-joy"></div>`;
    if (asosiy) {
        html += `<div class="u-actions">${asosiy}</div>`;
        if (mastery) html += `<div class="u-caption" style="text-align:center;margin-top:8px">Mavzu ${t.chegara}% natija bilan yopiladi.</div>`;
    }
    if (!qatorlar.length && !asosiy) {
        html += EmptyState('book', "Bu mavzu bo'yicha materiallar hali joylanmagan",
            "Hozircha keyingi mavzuga o'ting.", Button('Mavzular', "navBolim('learn')", 'secondary'));
    }
    root.innerHTML = html;
    if (U.videoOch) { U.videoOch = false; uVideo(); }
}
window.uTopicChiz = uTopicChiz;

function uResursQator(icon, title, meta, onclick, qulf) {
    return `<button class="u-item" onclick="${onclick}">
        <span class="u-item__lead">${uIcon(icon, 'u-icon--sm')}</span>
        <div class="u-item__main">
            <div class="u-item__title">${title}</div>
            <div class="u-item__meta">${meta}</div>
        </div>
        ${qulf ? uIcon('lock', 'u-icon--sm u-chev') : uIcon('chev', 'u-chev u-icon--sm')}
    </button>`;
}

/* Video: YouTube bo'lsa shu yerda, Telegram nusxasi bo'lsa — botga. */
async function uVideo() {
    const t = U.mavzu;
    if (!t) return;
    uHodisa('video_open', t.id);
    const joy = uRoot('u-video-joy');
    let d;
    try {
        d = await api('/api/topic-video/' + t.id);
    } catch (e) { d = { holat: 'xato' }; }
    if (d.holat === 'youtube') {
        joy.innerHTML = `<div class="u-sec">
            <div class="u-small" style="margin-bottom:8px">${uEsc(d.nom || 'Video dars')}</div>
            <div class="u-video"><iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(d.video_id)}"
                title="Video dars" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>
        </div>`;
        return;
    }
    if (d.holat === 'qulf') return uPremium('video');
    // Telegram nusxasi yoki qism videosi — botdagi yuborish yo'li.
    if (window.J) {
        J.mavzu = { id: t.id, nom: t.nom };
        return jVideoSora(null);
    }
}
window.uVideo = uVideo;

function uTest(topicId) {
    const t = U.mavzu;
    haptic('medium');
    uHodisa('test_start', topicId);
    J.mavzu = { id: topicId, nom: t ? t.nom : '' };
    J.qismlar = (t && t.qismlar) || [];
    J.chegara = (t && t.chegara) || J.chegara;
    J.fan_turi = t ? t.fan_turi : 'mastery';
    J.nazariya_bor = !!(t && t.nazariya_bor);
    J.video_bor = !!(t && t.video_bor);
    navigate('journey');
    jOlchov();
}
window.uTest = uTest;

/* ───────────────────────── NAZARIYA O'QUVCHISI ───────────────────────── */

function uReader(topicId) {
    U.readerId = topicId;
    if (SAHIFA === 'reader') return uReaderChiz(topicId);
    navigate('reader');
}

async function uReaderChiz(topicId) {
    const root = uRoot('reader-root');
    const t = U.mavzu && U.mavzu.id === topicId ? U.mavzu : null;
    root.innerHTML = PageHeader(t ? uEsc(t.nom) : 'Nazariya', { back: 'orqaga()', caption: 'Nazariya' }) + LoadingState('list');
    let r;
    try {
        r = await api(`/api/ui/nazariya/${topicId}`);
    } catch (e) {
        if (e.status === 403) return uPremium('nazariya');
        root.innerHTML = PageHeader('Nazariya', { back: 'orqaga()' }) + ErrorState(`uReader(${topicId})`, e);
        return;
    }
    uHodisa('theory_open', topicId);
    if (!r.qismlar.length) {
        root.innerHTML = PageHeader(uEsc(r.mavzu), { back: 'orqaga()' })
            + EmptyState('theory', "Nazariya betlari hozir ochilmadi", "Birozdan keyin qayta urinib ko'ring.",
                Button('Qayta urinish', `uReader(${topicId})`, 'secondary'));
        return;
    }
    await jBelgiTayyorla();
    const koplik = r.qismlar.length > 1;
    let html = PageHeader(uEsc(r.mavzu), { back: 'orqaga()', caption: 'Nazariya' });
    r.qismlar.forEach(q => {
        if (koplik) html += `<div class="u-section u-reader__part u-wrap">${uEsc(q.nom)}</div>`;
        // MATN QAVATI (20.09.2026). Qism-mavzuning PDF qo'llanmasi
        // bo'lmasa server `tur: "matn"` qaytaradi — botdagi zaxira
        // qavatning o'zi (`subtopics.description` / `topics.description`).
        // Ilgari Mini App faqat PDF ni bilardi va bunday mavzuda bo'sh
        // ekran ko'rsatardi. Matn HTML sifatida emas, qochirilgan holda
        // chiqadi; abzatslar saqlanadi.
        if (q.tur === 'matn') {
            html += `<div class="u-card u-reader__matn u-wrap">${
                uEsc(q.matn || '').split(/\n{2,}/).map(
                    p => `<p>${p.replace(/\n/g, '<br>')}</p>`).join('')}</div>`;
            return;
        }
        html += '<div class="u-reader">';
        for (let i = 1; i <= q.betlar; i++) {
            // Tartib qat'iy: qism → bet raqami. `loading=lazy` — faqat
            // ko'rinayotgan betlar yuklanadi.
            html += `<div class="u-reader__page">
                <div class="u-skel"></div>
                <img loading="lazy" decoding="async" alt="${uEsc(q.nom)} — ${i}-bet"
                     src="${jRasm(`/api/j/rasm/nazariya/${q.qism_id}/${i}`)}"
                     onload="this.previousElementSibling && this.previousElementSibling.remove()"
                     onerror="jRasmXato(this)" onclick="uZoom(this.src)">
            </div>`;
        }
        html += '</div>';
    });
    const t2 = U.mavzu && U.mavzu.id === topicId ? U.mavzu : null;
    html += `<div class="u-card" style="margin-top:24px">
        <div class="u-section">Mavzuni tekshirib ko'ramizmi?</div>
        <div class="u-actions">
            ${t2 && t2.savol_soni > 0 ? Button('Testni boshlash', `uTest(${topicId})`, 'primary', 'test') : ''}
            ${t2 && t2.video_bor ? Button('Video', 'uVideoOrqa()', 'secondary', 'video') : ''}
            ${Button('Mavzuga qaytish', `uTopic(${topicId})`, 'ghost')}
        </div>
    </div>`;
    root.innerHTML = html;
    window.scrollTo(0, 0);
}
window.uReader = uReader;
window.uReaderChiz = uReaderChiz;

function uVideoOrqa() {
    const t = U.mavzu;
    if (!t) return;
    U.videoOch = true;
    uTopic(t.id);
}
window.uVideoOrqa = uVideoOrqa;

function uZoom(src) {
    let z = uRoot('u-zoom');
    if (!z) {
        z = Object.assign(document.createElement('div'), { id: 'u-zoom', className: 'u-zoom' });
        z.innerHTML = '<button class="u-zoom__close" onclick="uZoomYop()">Yopish</button><img alt="Kattalashtirilgan bet">';
        document.body.appendChild(z);
    }
    z.querySelector('img').src = src;
    z.classList.add('show');
    z.scrollTo(0, 0);
    haptic('light');
}
function uZoomYop() { const z = uRoot('u-zoom'); if (z) z.classList.remove('show'); }
window.uZoom = uZoom;
window.uZoomYop = uZoomYop;

/* ───────────────────────── TAKRORLASH / XATOLAR ───────────────────────── */

function uReviewTab(tab) {
    U.reviewTab = tab;
    if (SAHIFA !== 'review') navBolim('review');
    else uReview();
}
window.uReviewTab = uReviewTab;

async function uReview() {
    const root = uRoot('review-root');
    if (!root) return;
    const tab = U.reviewTab;
    const seg = `<div class="u-seg" role="tablist" style="margin-bottom:16px">
        <button class="u-seg__btn" role="tab" aria-selected="${tab === 'takror'}" onclick="uReviewTab('takror')">Takrorlash</button>
        <button class="u-seg__btn" role="tab" aria-selected="${tab === 'xato'}" onclick="uReviewTab('xato')">Xatolar</button>
    </div>`;
    root.innerHTML = PageHeader('Takrorlash') + seg + LoadingState('list');
    if (tab === 'xato') return uXatolar(root, seg);

    uHodisa('review_open');
    let r;
    try {
        r = await api('/api/ui/takrorlash');
    } catch (e) {
        root.innerHTML = PageHeader('Takrorlash') + seg + ErrorState('uReview()', e);
        return;
    }
    const qator = (x, meta, action) => `<button class="u-item" onclick="${action}">
        <div class="u-item__main"><div class="u-item__title">${uEsc(x.mavzu)}</div>
        <div class="u-item__meta">${meta}</div></div>${uIcon('chev', 'u-chev u-icon--sm')}</button>`;

    let html = PageHeader('Takrorlash') + seg;
    html += `<div class="u-sec__head"><span class="u-section">Bugun</span>
             ${r.bugun.length ? StatusBadge('primary', `${r.bugun.length} ta`) : ''}</div>`;
    html += r.bugun.length
        ? `<div class="u-list">${r.bugun.map(x => qator(x, `${x.bosqich + 1}-takror · ${r.savol_soni} ta savol`, `uTopic(${x.topic_id})`)).join('')}</div>`
        : `<div class="u-card u-card--flat">${EmptyState('check', 'Bugungi takrorlashlar bajarildi',
            r.keyin.length ? 'Keyingisi pastda ko‘rsatilgan.' : 'Mavzu 80% bilan yopilgach, u 7, 30 va 90 kundan keyin takrorlanadi.')}</div>`;
    if (r.keyin.length) {
        html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Keyinroq</span></div>
            <div class="u-list">${r.keyin.map(x => qator(x, `${x.qolgan_kun} kundan keyin`, `uTopic(${x.topic_id})`)).join('')}</div></div>`;
    }
    if (r.tugagan.length) {
        html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Tugallangan</span></div>
            <div class="u-list">${r.tugagan.map(x => qator(x, 'Uchala takror o‘tildi', `uTopic(${x.topic_id})`)).join('')}</div></div>`;
    }
    root.innerHTML = html;
}
window.uReview = uReview;

async function uXatolar(root, seg) {
    uHodisa('mistakes_open');
    let r;
    try {
        r = await api('/api/ui/xatolar');
    } catch (e) {
        root.innerHTML = PageHeader('Takrorlash') + seg + ErrorState('uReview()', e);
        return;
    }
    let html = PageHeader('Takrorlash') + seg;
    if (!r.jami) {
        root.innerHTML = html + `<div class="u-card u-card--flat">${EmptyState('check',
            "Hozircha qayta ishlash kerak bo'lgan xato yo'q",
            "Testda xato qilgan savollaringiz shu yerga tushadi va qayta ishlaganingizda ro'yxatdan chiqadi.",
            Button('Mavzularga o‘tish', "navBolim('learn')", 'secondary'))}</div>`;
        return;
    }
    html += `<div class="u-card u-card--hero">
        <div class="u-section">Qayta ishlash kerak: ${r.jami} ta savol</div>
        <div class="u-small" style="margin-top:4px">To'g'ri ishlangan savol ro'yxatdan chiqadi.</div>
        <div class="u-actions">${Button('Xatolarni qayta ishlash', 'uXatoMashq()', 'primary', 'repeat')}</div>
    </div>`;
    const blok = (nom, items) => items.length ? `<div class="u-sec">
        <div class="u-sec__head"><span class="u-section">${nom}</span>${StatusBadge('neutral', `${items.length} ta`)}</div>
        <div class="u-list">${items.map(x => `<div class="u-item">
            <div class="u-item__main">
                <div class="u-item__title">${uEsc(x.savol) || (x.rasmli ? 'Rasmli savol' : 'Savol')}</div>
                <div class="u-item__meta">${uEsc(x.mavzu)}${x.vaqt ? ' · ' + uEsc(x.vaqt) : ''}</div>
            </div></div>`).join('')}</div></div>` : '';
    html += blok('Bugungi xatolar', r.bugungi) + blok('Oldingi xatolar', r.oldingi);
    root.innerHTML = html;
    if (window.renderMath) renderMath(root);
}

async function uXatoMashq() {
    haptic('medium');
    navigate('journey');
    jHtml(LoadingState());
    try {
        const r = await api('/api/ui/xatolar/mashq', { method: 'POST', body: '{}' });
        J.mavzu = { id: 0, nom: 'Xatolar ustida ishlash' };
        J.qismlar = [];
        J.fan_turi = null;
        jSessiyaBoshla(r, 'xato', null);
    } catch (e) {
        if (e.status === 403) return jLimitTugadi();
        jHtml(e.status === 404
            ? EmptyState('check', "Qayta ishlash kerak bo'lgan xato yo'q", '', Button('Orqaga', "navBolim('review')", 'secondary'))
            : ErrorState('uXatoMashq()', e));
    }
}
window.uXatoMashq = uXatoMashq;

/* ───────────────────────── NATIJALAR ───────────────────────── */

async function uResults(davr) {
    if (davr) U.natijaDavr = davr;
    const root = uRoot('results-root');
    if (!root) return;
    const d = U.natijaDavr;
    const seg = `<div class="u-seg" role="tablist">
        ${[['bugun', 'Bugun'], ['7', '7 kun'], ['umumiy', 'Umumiy']].map(([k, v]) =>
            `<button class="u-seg__btn" role="tab" aria-selected="${d === k}" onclick="uResults('${k}')">${v}</button>`).join('')}
    </div>`;
    root.innerHTML = PageHeader('Natijalar') + seg + LoadingState('list');

    let n, rt, ob;
    try {
        [n, rt, ob] = await Promise.all([
            api(`/api/ui/natijalar?davr=${d}`),
            api('/api/ui/reyting').catch(() => null),
            api('/api/ui/obuna').catch(() => null),
        ]);
    } catch (e) {
        root.innerHTML = PageHeader('Natijalar') + seg + ErrorState('uResults()', e);
        return;
    }

    const box = (label, value, sub = '') => `<div class="u-metric-box">
        <div class="u-caption">${label}</div>
        <div class="u-metric">${value}</div>
        ${sub ? `<div class="u-caption">${sub}</div>` : ''}
    </div>`;
    let metrics = box('Javoblar', n.javob, n.javob ? `${n.togri} ta to'g'ri` : '');
    metrics += box('Aniqlik', n.aniqlik == null ? '—' : `${n.aniqlik}%`, n.aniqlik == null ? "Hali javob yo'q" : '');
    if (n.fan_turi === 'mastery' && n.ozlashtirish) {
        metrics += box('Yopilgan mavzular', `${n.ozlashtirish.yopilgan}`, `${n.ozlashtirish.jami} tadan`);
    } else if (d === 'bugun') {
        metrics += box('Kunlik maqsad', `${n.javob}`, `${n.norma} tadan`);
    } else {
        metrics += box('Faol kunlar', `${n.faol_kun}`);
    }
    metrics += box('Ketma-ket kunlar', `${n.streak}`, n.takror_bugun ? `${n.takror_bugun} ta takror kutmoqda` : '');

    let html = PageHeader('Natijalar', { caption: uEsc(n.fan) }) + seg
        + `<div class="u-metrics" style="margin-top:16px">${metrics}</div>`;

    // Obuna
    if (ob) {
        html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Obuna</span></div>`;
        if (ob.obunalar.length) {
            html += `<div class="u-list">${ob.obunalar.map(o => `<div class="u-item">
                <div class="u-item__main"><div class="u-item__title">${uEsc(o.fan)}</div>
                <div class="u-item__meta">${o.tugash ? `Tugash sanasi: ${uSana(o.tugash)}` : 'Jamoa a‘zosi'}</div></div>
                ${StatusBadge(o.holat === 'jamoa' ? 'primary' : 'success', o.holat === 'jamoa' ? 'Jamoa' : 'Faol', 'check')}
            </div>`).join('')}</div>`;
        } else {
            html += `<button class="u-card u-card--tap" onclick="uPremium()">
                <div class="u-row"><div class="u-row__main"><div class="u-item__title">Bepul tarif</div>
                <div class="u-caption">Kuniga ${ob.bepul_limit} ta savol. Premium imkoniyatlarini ko'rish</div></div>
                ${uIcon('chev', 'u-chev u-icon--sm')}</div></button>`;
        }
        html += '</div>';
    }

    // Reyting
    if (rt && rt.top.length) {
        const menTopda = rt.top.some(x => x.men);
        html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Reyting</span>
            <span class="u-caption">Zehan Coin bo'yicha</span></div>
            <div class="leaderboard-list">${rt.top.map(x => `<div class="lb-item ${x.men ? 'is-me' : ''}">
                <div class="lb-rank">${x.orin}</div>
                <div class="lb-info"><div class="lb-name">${uEsc(x.ism)}${x.men ? ' (siz)' : ''}</div></div>
                <div class="lb-xp">${x.xp}</div></div>`).join('')}
            ${menTopda ? '' : `<div class="lb-item is-me"><div class="lb-rank">${rt.men.orin}</div>
                <div class="lb-info"><div class="lb-name">Siz: ${rt.men.orin}-o'rin</div></div>
                <div class="lb-xp">${rt.men.xp}</div></div>`}
            </div></div>`;
    }

    // Boshqa bo'limlar
    html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Boshqa</span></div>
        <div class="u-list">
            ${uMenuQator('trophy', 'Mock testlar', "Botda ochiladi", 'uMockBot()')}
            ${uMenuQator('star', 'Premium imkoniyatlari', '', 'uPremium()')}
            ${uMenuQator('chat', 'Yordam so‘rash', 'Mutaxassisga yozish', 'uYordam()')}
            ${uMenuQator('moon', 'Mavzu: yorug‘ / qorong‘i', `<span id="theme-value">${uMavzuNomi()}</span>`, 'toggleTheme()')}
            <div id="menyu-tahlil" style="display:none">${uMenuQator('list', 'Kim oqsayapti', 'Mutaxassis tahlili', "navigate('tahlil')")}</div>
            <div id="menyu-admin" style="display:none">${uMenuQator('shield', 'Admin paneli', '', "navigate('admin')")}</div>
        </div></div>`;
    root.innerHTML = html;
    if (window.checkAdmin) checkAdmin();
}
window.uResults = uResults;

function uMenuQator(icon, title, meta, onclick) {
    return `<button class="u-item" onclick="${onclick}">
        <span class="u-item__lead">${uIcon(icon, 'u-icon--sm')}</span>
        <div class="u-item__main"><div class="u-item__title">${title}</div>
        ${meta ? `<div class="u-item__meta">${meta}</div>` : ''}</div>
        ${uIcon('chev', 'u-chev u-icon--sm')}</button>`;
}

function uSana(iso) {
    const [y, m, d] = String(iso).split('-');
    return d && m && y ? `${d}.${m}.${y}` : iso;
}

function uMavzuNomi() {
    const t = (document.documentElement.dataset.themeMode || 'auto');
    return t === 'dark' ? 'Qorong‘i' : (t === 'light' ? 'Yorug‘' : 'Avtomatik');
}
window.uMavzuNomi = uMavzuNomi;

function uTelegramOch(link) {
    const t = window.Telegram && Telegram.WebApp;
    if (t && t.openTelegramLink) {
        try { t.openTelegramLink(link); return; } catch (e) { /* zaxira pastda */ }
    }
    window.open(link, '_blank');
}

function uYordam() {
    uHodisa('help_request', U.mavzu ? U.mavzu.id : null);
    const admin = (window.SOZLAMA && SOZLAMA.admin) || '';
    if (admin) uTelegramOch(`https://t.me/${admin}`);
    else toast("Savolingizni botga yozing", 'success');
}
window.uYordam = uYordam;

function uMockBot() {
    const bot = (window.SOZLAMA && SOZLAMA.bot) || 'uzzehn_bot';
    uTelegramOch(`https://t.me/${bot}?start=mock`);
}
window.uMockBot = uMockBot;

/* ───────────────────────── PREMIUM ───────────────────────── */

function uPremium(sabab) {
    U.premiumSabab = sabab || null;
    if (SAHIFA === 'premium') return uPremiumChiz(U.premiumSabab);
    navigate('premium');
}

async function uPremiumChiz(sabab) {
    uHodisa('premium_view');
    const root = uRoot('premium-root');
    root.innerHTML = PageHeader('Premium', { back: 'orqaga()' }) + LoadingState('list');
    let ob;
    try {
        ob = await api('/api/ui/obuna');
    } catch (e) {
        root.innerHTML = PageHeader('Premium', { back: 'orqaga()' }) + ErrorState('uPremium()', e);
        return;
    }
    const sabablar = {
        video: 'Video darslar kurs a‘zolari uchun ochiq.',
        nazariya: 'Nazariya qo‘llanmalari kurs a‘zolari uchun ochiq.',
    };
    let html = PageHeader('Premium', { back: 'orqaga()', caption: uEsc(ob.fan) });
    if (sabab && sabablar[sabab] && !ob.premium) {
        html += `<div class="u-card u-card--flat" style="margin-bottom:12px">${uIcon('lock', 'u-icon--sm')} <span class="u-small">${sabablar[sabab]}</span></div>`;
    }
    if (ob.obunalar.length) {
        html += `<div class="u-sec__head"><span class="u-section">Sizning obunangiz</span></div>
            <div class="u-list">${ob.obunalar.map(o => `<div class="u-item">
                <div class="u-item__main"><div class="u-item__title">${uEsc(o.fan)}</div>
                <div class="u-item__meta">${o.tugash ? `Tugash sanasi: ${uSana(o.tugash)}` : 'Jamoa a‘zosi'}</div></div>
                ${StatusBadge('success', 'Faol', 'check')}</div>`).join('')}</div>`;
    }
    html += `<div class="u-sec"><div class="u-sec__head"><span class="u-section">Premium'da nima bor</span></div>
        <div class="u-list">${ob.imkoniyatlar.map(i => `<div class="u-item">
            <span class="u-item__lead">${uIcon('check', 'u-icon--sm')}</span>
            <div class="u-item__main"><div class="u-item__title">${uEsc(i.nom)}</div>
            <div class="u-item__meta">${uEsc(i.izoh)}</div></div></div>`).join('')}</div></div>`;
    html += `<div class="u-actions">
        ${ob.admin ? Button('Murojaat qilish', `uTelegramOch('https://t.me/${uEsc(ob.admin)}')`, 'primary', 'chat') : ''}
        ${Button('Tariflarni botda ko‘rish', 'showPremium()', 'secondary')}
    </div>`;
    root.innerHTML = html;
}
window.uPremium = uPremium;
window.uPremiumChiz = uPremiumChiz;
window.uTelegramOch = uTelegramOch;

/* Bepul chegara tugadi — AVVAL natija, keyin taklif (PROMPT 6 §45). */
async function jLimitTugadi() {
    let b = null;
    try { b = (await api('/api/ui/home')).bugun; } catch (e) { /* natijasiz ham ko'rsatamiz */ }
    const foiz = b && b.javob ? Math.round(100 * b.togri / b.javob) : null;
    jHtml(`
        ${b && b.javob ? `<div class="u-card u-result">
            <div class="u-eyebrow">Bugungi natija</div>
            <div class="u-metrics" style="margin-top:12px;text-align:left">
                <div class="u-metric-box"><div class="u-caption">Savollar</div><div class="u-metric">${b.javob}</div></div>
                <div class="u-metric-box"><div class="u-caption">To'g'ri</div><div class="u-metric">${b.togri}</div></div>
            </div>
            <div class="u-result__pct" style="margin-top:12px">${foiz}%</div>
        </div>` : ''}
        <div class="u-card" style="margin-top:12px">
            <div class="u-section">Bugungi bepul savollaringiz yakunlandi</div>
            <div class="u-small" style="margin-top:4px">Ertaga yana ochiladi.</div>
            <div class="u-actions">
                ${Button('Premium imkoniyatlari', 'uPremium()', 'primary', 'star')}
                ${Button('Murojaat qilish', 'uYordam()', 'secondary', 'chat')}
            </div>
        </div>`);
}
window.jLimitTugadi = jLimitTugadi;
