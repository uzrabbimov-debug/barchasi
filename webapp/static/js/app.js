/* =====================================================================
   USTOZ — Mini App frontend v2.0
   ===================================================================== */

const tg = window.Telegram?.WebApp;
if (tg) {
    tg.expand();
    tg.ready();
    // Yopish tasdig'i BOSHIDA yoqilmaydi. Ilgari shu yerda
    // `enableClosingConfirmation()` turardi va ilova yopilganda
    // Telegram «Changes that you made may not be saved» deb so'rardi —
    // reyting ko'rib chiqqan odamdan ham. Hech narsa o'zgarmagan
    // bo'lsa, ogohlantirish yolg'on va odam uni o'qimay bosib
    // o'tishga o'rganadi. Endi u FAQAT mock test davomida yoqiladi
    // (`yopishniTasdiqla`) — o'sha yerda haqiqatan yo'qotadigan narsa
    // bor: yarim ishlangan variant.
    // Brend rangi (navy). v2.js ham o'rnatadi — bu yerda erta chaqiriladi,
    // ilova ochilayotganda sarlavha bir lahza eski rangda turmasin.
    uzSxema();
}

/* Yorug'/qorong'i rejim (02.12.2026). Sukut — Telegram mavzusi; foydalanuvchi
 * Profil → «Mavzu» orqali majburan tanlashi mumkin. CSS faqat
 * <html data-scheme> ga qaraydi; Telegram sarlavha rangi ham shu tokenlardan. */
function uzSxema() {
    const tanlov = document.documentElement.dataset.theme || localStorage.getItem('theme') || 'auto';
    const tgs = (window.Telegram && Telegram.WebApp && Telegram.WebApp.colorScheme) || null;
    const tizim = window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    const sxema = tanlov === 'auto' ? (tgs || tizim) : tanlov;
    document.documentElement.dataset.scheme = sxema;
    const fon = getComputedStyle(document.documentElement).getPropertyValue('--c-bg').trim() || (sxema === 'dark' ? '#0E1024' : '#F4F5FA');
    const meta = document.getElementById('meta-rang'); if (meta) meta.setAttribute('content', fon);
    const w = window.Telegram && Telegram.WebApp;
    if (w) {
        try { w.setHeaderColor(fon); } catch (e) {}
        try { w.setBackgroundColor(fon); } catch (e) {}
        try { w.setBottomBarColor && w.setBottomBarColor(fon); } catch (e) {}
    }
}
window.uzSxema = uzSxema;
try { window.Telegram && Telegram.WebApp && Telegram.WebApp.onEvent('themeChanged', uzSxema); } catch (e) {}

/* Yopish tasdig'ini yoqib-o'chiradi.
 *
 * Faqat yo'qotiladigan ish bo'lganda chaqiriladi: mock test
 * boshlanganda yoqiladi, tugaganda yoki tashlab ketilganda
 * o'chiriladi. */
function yopishniTasdiqla(yoqilsin) {
    if (!tg) return;
    try {
        if (yoqilsin) tg.enableClosingConfirmation();
        else tg.disableClosingConfirmation();
    } catch (e) {}
}

const API_BASE = '';

// ===== State =====
let currentUser = null;
let currentTopicId = 0;
let currentTest = null;
let sessionStats = { total: 0, correct: 0, xpEarned: 0, xatolar: [] };
let testStartTime = 0;
let timerInterval = null;
let tutorHistory = [];
let mockState = null;
let allTopics = [];

// ===== API helpers =====
async function api(path, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
    };
    const initData = window.TgAuth ? TgAuth.initData() : (tg && tg.initData) || '';
    if (initData) {
        headers['X-Telegram-Init-Data'] = initData;
    }
    // Zaxira: bot imzolagan belgi. Telegram imzosi kelmagan holatda
    // kirish shu bilan tasdiqlanadi (iOS'da kuzatilgan holat).
    const belgi = window.TgAuth && TgAuth.belgi ? TgAuth.belgi() : '';
    if (belgi) {
        headers['X-Uzzehn-Belgi'] = belgi;
    }
    try {
        const resp = await fetch(API_BASE + path, { ...options, headers });
        if (!resp.ok) {
            const err = await resp.json().catch(() => ({ detail: 'Network error' }));
            let msg = err.detail || `HTTP ${resp.status}`;
            // 401 — server aytgan SABAB ko'rsatiladi. Ilgari bu yerda
            // bitta umumiy yozuv turardi va nosozlikni topib
            // bo'lmasdi: imzo mos emasmi, muddat o'tganmi, boshqa
            // botdan ochilganmi — bilinmasdi.
            if (resp.status === 401) {
                msg = (err.detail || 'Kirish tasdiqlanmadi')
                    + ' — mini ilovani qayta oching yoki /start bosing.';
            }
            const error = new Error(msg);
            error.status = resp.status;
            throw error;
        }
        return await resp.json();
    } catch (e) {
        console.error('API error:', e);
        throw e;
    }
}

// ===== KaTeX rendering =====
//
// KaTeX DANGASA yuklanadi (v2, 03.11.2026). Ilgari u har ochilishda
// <head> dan yuklanardi (~280 KB), holbuki tarix, geografiya va biologiya
// savollarida formula deyarli yo'q. Endi faqat matnda formula belgisi
// bo'lsa yuklanadi; yuklangach o'sha element qayta chiziladi.
const KATEX = 'https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/';
let _katexVada = null;
function _formulaBormi(el) {
    const t = el && el.textContent || '';
    return t.indexOf('$') >= 0 || t.indexOf('\\(') >= 0 || t.indexOf('\\[') >= 0;
}
function katexYukla() {
    if (window.renderMathInElement) return Promise.resolve();
    if (_katexVada) return _katexVada;
    const skript = (src) => new Promise((ok, yoq) => {
        const s = document.createElement('script');
        s.src = src; s.onload = ok; s.onerror = yoq; document.head.appendChild(s);
    });
    const css = document.createElement('link');
    css.rel = 'stylesheet'; css.href = KATEX + 'katex.min.css';
    document.head.appendChild(css);
    _katexVada = skript(KATEX + 'katex.min.js')
        .then(() => skript(KATEX + 'contrib/auto-render.min.js'))
        .catch((e) => { _katexVada = null; console.warn('KaTeX yuklanmadi', e); });
    return _katexVada;
}
function renderMath(element) {
    if (!element) return;
    if (!window.renderMathInElement) {
        if (_formulaBormi(element)) katexYukla().then(() => { if (window.renderMathInElement) renderMath(element); });
        return;
    }
    try {
        renderMathInElement(element, {
            delimiters: [
                { left: '$$', right: '$$', display: true },
                { left: '$', right: '$', display: false },
                { left: '\\(', right: '\\)', display: false },
                { left: '\\[', right: '\\]', display: true },
            ],
            throwOnError: false,
            errorColor: '#ef4444',
        });
    } catch (e) {
        console.warn('KaTeX render error:', e);
    }
}

function renderMathIn(selector) {
    document.querySelectorAll(selector).forEach(renderMath);
}

// ===== Navigation =====
//
// Qaysi sahifadan kelinganini eslab qolamiz. Ilgari har bir «←»
// tugmasi `navigate('home')` deb yozilgan edi: Menyu → Reyting →
// «←» bosilsa odam Menyuga emas, bosh sahifaga tushib qolardi va
// Menyuni qaytadan qidirardi.
let SAHIFA = 'home';
let ORQA = [];

// Har sahifa uchun ma'lumot yuklovchi. Ilgari bu `if` zanjiri edi;
// bittasi xato tashlasa keyingilari ham bajarilmasdi va ekran yarim
// holatda qolardi.
const YUKLOVCHILAR = {
    home: () => loadHome(),
    topics: () => loadAllTopics(),
    leaderboard: () => loadLeaderboard(),
    profile: () => loadProfile(),
    mock: () => initMock(),
    menyu: () => loadMenyu(),
    tahlil: () => loadTahlil(),
    admin: () => loadAdmin(),
    coin: () => loadCoin(),
};

function navigate(page, eslab = true) {
    const target = document.querySelector(`[data-page="${page}"]`);
    if (!target) {
        // Bunday sahifa yo'q — ekranni bo'shatib qo'ymaymiz.
        console.error('navigate: sahifa topilmadi:', page);
        return;
    }

    if (eslab && SAHIFA && SAHIFA !== page) {
        ORQA.push(SAHIFA);
        if (ORQA.length > 20) ORQA.shift();
    }
    SAHIFA = page;

    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    target.classList.add('active');

    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const nav = document.querySelector(`.nav-item[data-target="${page}"]`);
    if (nav) nav.classList.add('active');

    window.scrollTo(0, 0);
    haptic('light');
    // Telegram «◀︎ Orqaga» tugmasi: ildiz bo'limlarda yashirin, qolganida ko'rinadi.
    if (window.v2) v2.orqaTugma(page);

    // Yuklovchi yiqilsa ham sahifa almashgan bo'lib qoladi: odam
    // bosgan tugmasi ishlamagandek emas, xato xabarini ko'radi.
    const yukla = YUKLOVCHILAR[page];
    if (!yukla) return;
    try {
        const natija = yukla();
        if (natija && typeof natija.catch === 'function') {
            natija.catch(e => console.error('sahifa yuklanmadi:', page, e));
        }
    } catch (e) {
        console.error('sahifa yuklanmadi:', page, e);
    }
}

/* «←» tugmasi — kelingan sahifaga qaytaradi. */
function orqaga(zaxira = 'home') {
    const oldingi = ORQA.pop() || zaxira;
    navigate(oldingi, false);
}
window.orqaga = orqaga;

function goHome() {
    navigate('home');
}

// ===== Toast =====
function toast(msg, type = 'success') {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.className = `toast ${type} show`;
    if (tg && tg.HapticFeedback) {
        tg.HapticFeedback.notificationOccurred(type === 'error' ? 'error' : 'success');
    }
    setTimeout(() => t.classList.remove('show'), 2800);
}

function haptic(type = 'light') {
    // `success`/`error`/`warning` — bildirishnoma turlari, ular
    // `impactOccurred` ga berilsa Telegram xato qaytaradi va tebranish
    // umuman bo'lmaydi (journey.js aynan shunday chaqirardi).
    if (tg && tg.HapticFeedback) {
        try {
            if (type === 'success' || type === 'error' || type === 'warning') {
                tg.HapticFeedback.notificationOccurred(type);
            } else if (type === 'selection') {
                tg.HapticFeedback.selectionChanged();
            } else {
                tg.HapticFeedback.impactOccurred(type);
            }
        } catch(e) {}
    }
}

// ===== Modal =====
function openModal(html) {
    document.getElementById('modal-body').innerHTML = html;
    document.getElementById('modal').classList.add('show');
}

function closeModal() {
    document.getElementById('modal').classList.remove('show');
}

window.closeModal = closeModal;

// ===== HOME =====
async function loadHome() {
    try {
        const me = await api('/api/me');
        currentUser = me;
        renderUser(me);
        renderProgress(me.topics_progress || [], !!me.is_premium);
        loadWeakTopics();
    } catch (e) {
        if (e.status === 401) {
            document.getElementById('user-name').textContent = 'Dev rejimi';
            document.getElementById('daily-info').textContent = 'Mini App\'ni Telegram bot orqali oching';
        } else {
            toast('Profil yuklanmadi: ' + e.message, 'error');
        }
    }

    try {
        const topics = await api('/api/topics');
        allTopics = topics;
        renderTopics(topics);
    } catch (e) {
        // silent
    }
}

function renderUser(me) {
    document.getElementById('user-name').textContent = me.first_name || 'Foydalanuvchi';
    const roleEl = document.getElementById('user-role');

    if (me.is_premium) {
        let expText = '';
        if (me.premium_until) {
            const exp = new Date(me.premium_until);
            const daysLeft = Math.ceil((exp - new Date()) / 86400000);
            if (daysLeft > 0) expText = ` · ${daysLeft} kun qoldi`;
        }
        roleEl.textContent = '🎓 Kurs a’zosi' + expText;
        roleEl.classList.add('premium');
    } else {
        roleEl.textContent = '🆓 Bepul tarif';
        roleEl.classList.remove('premium');
    }

    // Qaysi FAN ochiqligi ko'rinib tursin. Bot va Mini App bitta
    // `current_subject_id` ga tayanadi; o'quvchi buni ko'rmasa,
    // botda tarixni tanlab, bu yerda begona mavzular ro'yxatini
    // ko'rib «buzilibdi» deb o'ylardi (05.09.2026).
    const fanEl = document.getElementById('user-subject');
    if (fanEl) {
        if (me.subject_name) {
            fanEl.textContent = '📚 ' + me.subject_name;
            fanEl.hidden = false;
        } else {
            fanEl.hidden = true;
        }
    }

    const sanoq = (id, n, fmt) => {
        const el = document.getElementById(id);
        if (window.v2) v2.sana(el, n, { fmt }); else el.textContent = fmt(n);
    };
    sanoq('stat-streak', me.streak || 0, (x) => String(Math.round(x)));
    sanoq('stat-xp', me.xp || 0, (x) => String(formatXp(Math.round(x))));
    sanoq('stat-acc', me.accuracy || 0, (x) => Math.round(x) + '%');

    if (me.daily_limit_remaining !== null && me.daily_limit_remaining !== undefined) {
        document.getElementById('daily-info').textContent =
            me.daily_limit_remaining > 0
                ? `Bugun yana ${me.daily_limit_remaining} ta bepul savol ishlay olasiz`
                : 'Bugungi bepul savollar tugadi — ertaga yangilari ochiladi';
    } else {
        document.getElementById('daily-info').textContent = '✨ Kurs a’zosi sifatida savollar cheklanmagan';
    }

    document.getElementById('premium-banner').style.display = me.is_premium ? 'none' : 'flex';

    const avatar = document.getElementById('user-avatar');
    if (me.streak >= 30) avatar.textContent = '🏆';
    else if (me.streak >= 7) avatar.textContent = '🔥';
    else if (me.first_name) avatar.textContent = me.first_name[0].toUpperCase();
    else avatar.textContent = '👤';
}

function formatXp(xp) {
    if (xp >= 1000000) return (xp / 1000000).toFixed(1) + 'M';
    if (xp >= 1000) return (xp / 1000).toFixed(1) + 'k';
    return xp;
}

function renderTopics(topics) {
    const grid = document.getElementById('topics-grid');
    if (!topics.length) {
        grid.innerHTML = bosEkran('📚', 'Bu fanda hali savolli mavzu yo‘q',
            'Fanni botdagi «🔄 Fan» tugmasi orqali almashtirish mumkin.');
        return;
    }
    grid.innerHTML = topics.slice(0, 6).map(t => `
        <div class="topic-card" onclick="goToTest(${t.id}); haptic('light');">
            <span class="topic-icon">${t.icon}</span>
            <div class="topic-name">${escapeHtml(t.name)}</div>
            <div class="topic-desc">${escapeHtml(t.description || '')}</div>
        </div>
    `).join('');
    if (window.v2) v2.stagger(grid);
}

/* Kurs taklifi — bepul o'quvchi premium bo'limga urinsa.
 * Chegara raqami serverdan keladi (`/api/sozlama`) — u qaror bilan
 * o'zgaradi va ekranda eski qiymat qolib ketmasin. */
function premiumTaklifiHtml(nima) {
    const admin = (window.SOZLAMA && SOZLAMA.admin) || 'uzzehnadmin1';
    return `
        <div class="empty-state">
            <div class="empty-emoji">💎</div>
            <div><b>${nima}</b> — kurs a'zolariga</div>
            <div style="margin:8px 0;font-size:13px;opacity:.75">
                Bepul: kuniga ${(window.SOZLAMA && SOZLAMA.kunlik_bepul) || '—'} ta test. Kursda: video darslar,
                nazariya, har savolning yechimi va shaxsiy tahlil.</div>
            <a class="btn btn-primary btn-small" target="_blank"
               href="https://t.me/${admin}">📞 Kursga yozilish</a>
        </div>`;
}

function renderProgress(progress, premium = true) {
    const list = document.getElementById('progress-list');
    if (!premium) {
        list.innerHTML = premiumTaklifiHtml('Mavzular boyicha tahlil');
        return;
    }
    if (!progress.length) {
        list.innerHTML = `
            <div class="empty-state">
                <div class="empty-emoji">📝</div>
                <div>Hali test ishlanmagan</div>
                <button class="btn btn-primary btn-small" onclick="goToTest(0)" style="margin-top:12px;">Boshlash</button>
            </div>
        `;
        return;
    }
    setTimeout(() => window.v2 && v2.stagger(list), 0);
    list.innerHTML = progress.slice(0, 5).map(p => {
        const cls = p.accuracy >= 80 ? 'success' : (p.accuracy >= 50 ? 'warning' : 'danger');
        return `
        <div class="progress-item" onclick="goToTest(${p.topic_id}); haptic('light');">
            <div class="progress-icon">${p.icon}</div>
            <div class="progress-info">
                <div class="progress-name">${escapeHtml(p.topic_name)}</div>
                <div class="progress-bar">
                    <div class="progress-bar-fill ${cls}" style="width: ${p.accuracy}%"></div>
                </div>
            </div>
            <div class="progress-value">${p.accuracy}%</div>
        </div>
        `;
    }).join('');
}

async function loadWeakTopics() {
    if (currentUser && currentUser.is_premium === false) {
        const c0 = document.getElementById('weak-topics');
        if (c0) c0.innerHTML = premiumTaklifiHtml('Zaif mavzular tahlili');
        return;
    }
    try {
        const weak = await api('/api/weak-topics');
        const container = document.getElementById('weak-topics');
        if (!weak.length) {
            container.innerHTML = '<div class="empty-state">5 tadan ko‘p test ishlangan mavzular shu yerda chiqadi</div>';
            return;
        }
        setTimeout(() => window.v2 && v2.stagger(container), 0);
        container.innerHTML = weak.map(w => `
            <div class="weak-item" onclick="goToTest(${w.topic_id}); haptic('light');">
                <div class="weak-emoji">${w.icon}</div>
                <div class="weak-info">
                    <div class="weak-name">${escapeHtml(w.name)}</div>
                    <div class="weak-meta">${w.attempts} ta test ishlangan</div>
                </div>
                <div class="weak-accuracy">${w.accuracy}%</div>
            </div>
        `).join('');
    } catch (e) {
        if (e.status === 403) {
            const c = document.getElementById('weak-topics');
            if (c) c.innerHTML = premiumTaklifiHtml('Zaif mavzular tahlili');
        }
    }
}

// ===== ALL TOPICS PAGE =====
async function loadAllTopics() {
    const grid = document.getElementById('topics-grid-full');
    if (!allTopics.length) {
        grid.innerHTML = window.v2 ? v2.skelet('royxat', 6) : '<div class="skeleton-loader"></div>';
        try {
            allTopics = await api('/api/topics');
        } catch(e) {
            // Ilgari bu yerda jim `return` turardi: sahifa bo'sh qolardi.
            grid.innerHTML = bosEkran('⚠️', 'Mavzular yuklanmadi', escapeHtml(e.message), 'loadAllTopics()');
            return;
        }
    }
    if (!allTopics.length) {
        grid.innerHTML = bosEkran('📚', 'Bu fanda hali savolli mavzu yo‘q');
        return;
    }
    grid.innerHTML = allTopics.map((t, i) => `
        <div class="topic-card" onclick="goToTest(${t.id}); haptic('light');">
            <span class="topic-icon">${t.icon}</span>
            <div class="topic-name">${escapeHtml(t.name)}</div>
            <div class="topic-desc">${escapeHtml(t.description || '')}</div>
            <span class="v2-raqam">${i + 1}</span>
        </div>
    `).join('');
    if (window.v2) v2.stagger(grid);
}

// ===== TEST =====
async function goToTest(topicId) {
    currentTopicId = topicId;
    sessionStats = { total: 0, correct: 0, xpEarned: 0, xatolar: [] };
    navigate('test');
    mavzuVideosi(topicId);   // kutmaymiz: video test yuklanishini kechiktirmasin
    await loadNextTest();
}

// Mavzu videosi — YouTube bo'lsa shu yerda ochiladi.
//
// Telegram nusxasi brauzerda ochilmaydi (`tg_file_id` faqat bot
// uchun), shuning uchun u holatda botga o'tish taklif qilinadi.
// Dars yo'qolmaydi — zaxira ataylab shunday ishlaydi.
async function mavzuVideosi(topicId) {
    const blok = document.getElementById('mavzu-video');
    if (!blok) return;
    blok.hidden = true;
    blok.innerHTML = '';
    let d;
    try {
        d = await api('/api/topic-video/' + topicId);
    } catch (e) { return; }

    if (d.holat === 'youtube') {
        blok.innerHTML =
            '<div class="video-nom">🎬 ' + escapeHtml(d.nom || 'Video dars') + '</div>' +
            '<div class="video-ramka"><iframe src="https://www.youtube-nocookie.com/embed/' +
            encodeURIComponent(d.video_id) + '" title="Video dars" frameborder="0" ' +
            'allow="accelerometer; encrypted-media; picture-in-picture" ' +
            'allowfullscreen></iframe></div>';
        blok.hidden = false;
    } else if (d.holat === 'telegram') {
        blok.innerHTML =
            '<div class="video-nom">🎬 ' + escapeHtml(d.nom || 'Video dars') +
            '</div><div class="video-izoh">Video darsni botda ko\'ring.</div>';
        blok.hidden = false;
    }
}

async function loadNextTest() {
    document.getElementById('test-feedback').classList.remove('active');
    document.getElementById('test-options').innerHTML = window.v2
        ? '<div class="v2-skel" style="height:56px"></div>'.repeat(4) : '';
    document.getElementById('test-question').innerHTML = window.v2
        ? '<div class="v2-skel" style="height:72px"></div>' : 'Yuklanmoqda…';

    try {
        const test = await api('/api/test/next', {
            method: 'POST',
            body: JSON.stringify({ topic_id: currentTopicId }),
        });
        currentTest = test;
        renderTest(test);
        startTimer();
    } catch (e) {
        if (e.status === 403) {
            toast('Bugungi bepul savollar tugadi — ertaga yangilari ochiladi', 'warning');
            setTimeout(goHome, 1500);
        } else {
            document.getElementById('test-options').innerHTML = '';
            document.getElementById('test-question').innerHTML = bosEkran(
                '⚠️', 'Savol yuklanmadi', escapeHtml(e.message), 'loadNextTest()');
        }
    }
}

function renderTest(test) {
    sessionStats.total += 1;
    document.getElementById('test-progress-text').textContent = `${sessionStats.total}-savol`;
    document.getElementById('test-progress-fill').style.width = Math.min(sessionStats.total * 20, 100) + '%';
    // `textContent` o'zi xavfsiz: ilgari bu yerda yana `escapeHtml` turardi
    // va nomdagi tutuq belgisi ekranda «&#039;» bo'lib chiqardi.
    document.getElementById('test-topic').textContent = `${test.topic_icon} ${test.topic_name}`;

    const qEl = document.getElementById('test-question');
    if (test.image_url) {
        // Tayyor savol rasmi: chizma va formulalar faqat unda to'g'ri ko'rinadi
        qEl.innerHTML = `<img src="${test.image_url}" alt="Savol" style="max-width:100%;border-radius:8px">`;
    } else {
        qEl.innerHTML = escapeHtml(test.question_text);
        renderMath(qEl);
    }

    const opts = document.getElementById('test-options');
    opts.innerHTML = test.options.map(opt => `
        <button class="option-btn" data-id="${opt.id}" onclick="selectAnswer('${opt.id}')">
            <div class="option-letter">${opt.id}</div>
            <div class="option-text">${escapeHtml(opt.text)}</div>
        </button>
    `).join('');
    if (window.v2) v2.stagger(opts);

    // Render math in options
    setTimeout(() => {
        document.querySelectorAll('.option-text').forEach(el => {
            // Replace $...$ patterns
            el.innerHTML = el.textContent;
            renderMath(el);
        });
    }, 10);
}

function startTimer() {
    testStartTime = Date.now();
    clearInterval(timerInterval);
    timerInterval = setInterval(() => {
        const sec = Math.floor((Date.now() - testStartTime) / 1000);
        document.getElementById('test-timer').textContent = `⏱ ${sec}s`;
    }, 1000);
}

async function selectAnswer(optionId) {
    haptic('medium');
    clearInterval(timerInterval);
    const timeSec = Math.floor((Date.now() - testStartTime) / 1000);

    document.querySelectorAll('.option-btn').forEach(b => b.classList.add('disabled'));

    try {
        const result = await api('/api/test/answer', {
            method: 'POST',
            body: JSON.stringify({
                test_id: currentTest.test_id,
                selected_option_id: optionId,
                time_seconds: timeSec,
            }),
        });
        showFeedback(result, optionId);
        if (result.is_correct) {
            sessionStats.correct += 1;
            haptic('success');
        } else {
            haptic('error');
            // Xatolar tahlili natija ekranida ko'rsatiladi.
            const tanlangan = (currentTest.options || []).find(o => o.id === optionId) || {};
            sessionStats.xatolar.push({
                savol: currentTest.question_text || '',
                rasmli: !!currentTest.image_url,
                sizniki: optionId, sizniki_matn: tanlangan.text || '',
                togri: result.correct_option_id, togri_matn: result.correct_option_text || '',
            });
        }
        sessionStats.xpEarned += result.xp_gain || 0;
    } catch (e) {
        toast(e.message, 'error');
        document.querySelectorAll('.option-btn').forEach(b => b.classList.remove('disabled'));
    }
}

function showFeedback(result, selectedId) {
    document.querySelectorAll('.option-btn').forEach(btn => {
        const id = btn.dataset.id;
        if (id === result.correct_option_id) {
            btn.classList.add('correct');
        } else if (id === selectedId && !result.is_correct) {
            btn.classList.add('incorrect');
        }
    });

    const fb = document.getElementById('test-feedback');
    const header = document.getElementById('feedback-header');
    const exp = document.getElementById('feedback-explanation');

    const tanga = result.xp_gain
        ? `<span class="v2-fb-tanga">+${result.xp_gain} Zehan Coin</span>` : '';
    if (result.is_correct) {
        header.innerHTML = `<div class="v2-fb-sar"><span>✅ To‘g‘ri!</span>${tanga}</div>`;
        header.className = 'feedback-header correct';
    } else {
        header.innerHTML = `<div class="v2-fb-sar"><span>❌ Noto‘g‘ri</span>${tanga}</div>
            <div class="v2-fb-tana">To‘g‘ri javob: <b>${escapeHtml(result.correct_option_id)})
            ${escapeHtml(result.correct_option_text || '')}</b></div>`;
        header.className = 'feedback-header incorrect';
    }

    // Izoh bo'lmasa bo'sh quti ko'rsatilmaydi.
    const izoh = (result.explanation || '').trim();
    exp.innerHTML = izoh ? '💡 <b>Tushuntirish</b><br>' + escapeHtml(izoh) : '';
    exp.style.display = izoh ? '' : 'none';
    renderMath(exp);

    fb.classList.add('active');
    fb.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function nextQuestion() {
    haptic('light');
    // Bepul to'plam shu yerda yakunlanadi — bu KUNLIK limit emas (u
    // serverda, /api/test/next 403 qaytaradi). Shuning uchun yozuv ham
    // «limit tugadi» demaydi: natijadan keyin yana boshlash mumkin.
    if (currentUser && !currentUser.is_premium && sessionStats.total >= 3) {
        toast('Bepul to‘plam yakunlandi — natijangizni ko‘ring', 'success');
        finishSession();
        return;
    }
    await loadNextTest();
}

/* Natija ekrani — halqa, Zehan Coin, xatolar tahlili va keyingi qadam.
 *
 * Raqamlarning hammasi shu sessiyada serverdan kelgan javoblardan
 * yig'iladi (`/api/test/answer`): bu yerda hech narsa taxmin qilinmaydi. */
function natijaHtml(o) {
    const foiz = o.jami ? Math.round(o.togri * 100 / o.jami) : 0;
    const chegara = o.chegara || 80;
    const sarlavha = foiz >= chegara ? 'Zo‘r natija! 🎉'
        : (foiz >= 50 ? 'Yaxshi ketyapsiz 💪' : 'Shu mavzuni yana bir ko‘ramiz 📚');
    const izoh = foiz >= chegara
        ? `${chegara}% chegaradan o‘tdingiz.`
        : `O‘tish chegarasi — ${chegara}%. Xatolarni ko‘rib chiqsangiz, keyingi safar osonroq bo‘ladi.`;
    // Uzun matn so'z chegarasida qisqartiriladi va «…» bilan tugaydi.
    const qisqa = (t, n) => {
        t = String(t || '').trim();
        if (t.length <= n) return escapeHtml(t);
        const k = t.slice(0, n);
        const b = k.lastIndexOf(' ');
        return escapeHtml((b > n * 0.6 ? k.slice(0, b) : k).replace(/[\s,.;:–-]+$/, '')) + '…';
    };
    const xatolar = (o.xatolar || []).slice(0, 10).map(x => `
        <div class="v2-xato">
            <div class="v2-xato-savol">${x.rasmli && !x.savol ? '🖼 Rasmli savol' : qisqa(x.savol, 160)}</div>
            <div class="v2-xato-javob">
                <span class="sizniki">Siz: ${escapeHtml(x.sizniki)}${x.sizniki_matn ? ') ' + qisqa(x.sizniki_matn, 70) : ''}</span>
                <span class="togrisi">To‘g‘ri: ${escapeHtml(x.togri)}${x.togri_matn ? ') ' + qisqa(x.togri_matn, 70) : ''}</span>
            </div>
        </div>`).join('');
    return `
        <div class="v2-natija">
            ${window.v2 ? v2.halqa(foiz, { chegara, izoh: 'to‘g‘ri javob' }) : `<div class="result-score">${foiz}%</div>`}
            <h3>${sarlavha}</h3>
            <p>${izoh}</p>
            <div class="v2-chiplar">
                <span class="v2-chip yashil">✅ ${o.togri}/${o.jami}</span>
                ${o.tanga ? `<span class="v2-chip oltin">💎 +${o.tanga} Zehan Coin</span>` : ''}
                ${o.streak ? `<span class="v2-chip">🔥 ${o.streak} kun</span>` : ''}
            </div>
        </div>
        ${xatolar ? `<details class="v2-blok" ${(o.xatolar || []).length <= 3 ? 'open' : ''}>
            <summary class="v2-blok-sar">📕 Xatolar tahlili <span>${o.xatolar.length} ta</span></summary>${xatolar}</details>` : ''}
        <div id="natija-zaif"></div>`;
}

/* Zaif mavzular — kurs a'zolariga (server 403 qaytarsa blok chiqmaydi). */
async function natijaZaif(joy) {
    const el = document.getElementById(joy);
    if (!el || !(currentUser && currentUser.is_premium)) return;
    try {
        const w = await api('/api/weak-topics');
        if (!w.length) return;
        el.innerHTML = `<div class="v2-blok"><div class="v2-blok-sar">🎯 Takrorlash kerak bo‘lgan mavzular</div>
            ${w.slice(0, 3).map(x => `<div class="v2-zaif"><span>${x.icon || '📚'}</span>
              <span class="nom">${escapeHtml(x.name)}</span><span class="foiz">${x.accuracy}%</span>
              <button onclick="goToTest(${x.topic_id})">Takrorlash</button></div>`).join('')}</div>`;
    } catch (e) { /* bepul o'quvchi yoki tarmoq — blok shunchaki chiqmaydi */ }
}

function finishSession() {
    clearInterval(timerInterval);
    navigate('result');
    const root = document.getElementById('result-root');
    root.innerHTML = natijaHtml({
        togri: sessionStats.correct, jami: sessionStats.total,
        tanga: sessionStats.xpEarned, streak: currentUser ? currentUser.streak : 0,
        xatolar: sessionStats.xatolar,
    }) + `
        <button class="btn btn-primary btn-full" onclick="goToTest(currentTopicId)">🔁 Shu mavzuda takrorlash</button>
        <button class="btn btn-ghost btn-full" onclick="journeyStart()">🚀 O‘quv yo‘liga qaytish</button>
        <button class="btn btn-ghost btn-full" onclick="goHome()">🏠 Bosh sahifa</button>`;
    if (window.v2) v2.jonlantir(root);
    haptic(sessionStats.total && sessionStats.correct * 100 / sessionStats.total >= 80 ? 'success' : 'light');
    natijaZaif('natija-zaif');
}
window.natijaHtml = natijaHtml;
window.natijaZaif = natijaZaif;

function exitTest() {
    if (sessionStats.total > 0) {
        finishSession();
    } else {
        goHome();
    }
}

// ===== LEADERBOARD =====
async function loadLeaderboard() {
    const list = document.getElementById('leaderboard-list');
    const ozimEl = document.getElementById('lb-ozim');
    const podEl = document.getElementById('lb-podium');
    list.innerHTML = window.v2 ? v2.skelet('royxat', 6) : '<div class="skeleton-loader"></div>';
    if (podEl) podEl.innerHTML = '';
    try {
        const [lb, me] = await Promise.all([
            api('/api/leaderboard?limit=50'),
            currentUser ? Promise.resolve(currentUser) : api('/api/me').catch(() => null),
        ]);
        if (me) currentUser = me;
        // O'z o'rni — har doim tepada (TOP-50 ga kirmasa ham ko'rinsin).
        if (ozimEl && me) {
            ozimEl.innerHTML = `<div class="v2-ozim" onclick="openCoin()">
                <div class="orin">${me.orin || '—'}</div>
                <div class="matn"><b>Sizning o‘rningiz</b><small>Umumiy reyting · Zehan Coin bo‘yicha</small></div>
                <div class="tanga">💎 ${formatXp(me.xp || 0)}</div></div>`;
        }
        if (!lb.length) {
            list.innerHTML = '<div class="empty-state">Reyting hali bo‘sh</div>';
            return;
        }
        const ism = (u) => escapeHtml(u.first_name) + (u.is_premium ? ' <span>💎</span>' : '');
        if (podEl && lb.length >= 3) {
            const ust = (u, k) => `<div class="v2-podium-ust o${u.rank}">
                <div class="medal">${['🥇', '🥈', '🥉'][u.rank - 1]}</div>
                <div class="ism">${ism(u)}</div><div class="ball">${formatXp(u.xp)}</div>
                <div class="ustun">${u.rank}</div></div>`;
            podEl.innerHTML = `<div class="v2-podium">${ust(lb[1])}${ust(lb[0])}${ust(lb[2])}</div>`;
        }
        const qolgan = lb.length >= 3 ? lb.slice(3) : lb;
        const menOrin = me && me.orin;
        list.innerHTML = qolgan.map(u => `
            <div class="lb-item ${u.rank === menOrin ? 'ozim' : ''}">
                <div class="lb-rank">${u.rank}</div>
                <div class="lb-info">
                    <div class="lb-name">${ism(u)}</div>
                    <div class="lb-meta">🔥 ${u.streak} kun ketma-ket</div>
                </div>
                <div class="lb-xp">${formatXp(u.xp)}</div>
            </div>`).join('') +
            '<p class="v2-izoh-kichik">Reyting barcha fanlar bo‘yicha yig‘ilgan Zehan Coin asosida.</p>';
        if (window.v2) v2.stagger(list);
    } catch (e) {
        list.innerHTML = bosEkran('⚠️', 'Reyting yuklanmadi',
            escapeHtml(e.message), 'loadLeaderboard()');
    }
}

// ===== PROFILE =====
async function loadProfile() {
    try {
        const me = await api('/api/me');
        currentUser = me;
        let expText = '';
        if (me.is_premium && me.premium_until) {
            expText = ' • ' + new Date(me.premium_until).toLocaleDateString('uz-UZ');
        }
        const roleClass = me.is_premium ? 'premium' : '';
        document.getElementById('profile-card').innerHTML = `
            <div style="position:relative;z-index:1;">
                <div class="profile-name">${escapeHtml(me.first_name || 'User')}</div>
                <div class="profile-role">
                    <span class="user-role ${roleClass}">${me.is_premium ? '💎 Premium' : '🆓 Bepul'}${expText}</span>
                </div>
                <div class="profile-stats">
                    <div class="profile-stat">
                        <div class="profile-stat-label">🔥 Ketma-ket</div>
                        <div class="profile-stat-value">${me.streak} kun</div>
                    </div>
                    <div class="profile-stat" onclick="openCoin()" style="cursor:pointer">
                        <div class="profile-stat-label">💎 Zehan Coin</div>
                        <div class="profile-stat-value">${formatXp(me.xp)}</div>
                    </div>
                    <div class="profile-stat">
                        <div class="profile-stat-label">🧪 Testlar</div>
                        <div class="profile-stat-value">${me.total_tests}</div>
                    </div>
                    <div class="profile-stat">
                        <div class="profile-stat-label">🎯 Aniqlik</div>
                        <div class="profile-stat-value">${me.accuracy}%</div>
                    </div>
                    <div class="profile-stat" onclick="navigate('leaderboard')" style="cursor:pointer">
                        <div class="profile-stat-label">🏆 Reytingda</div>
                        <div class="profile-stat-value">${me.orin || '—'}-o‘rin</div>
                    </div>
                    <div class="profile-stat">
                        <div class="profile-stat-label">📅 Bu hafta</div>
                        <div class="profile-stat-value">${me.week_tests || 0} ta</div>
                    </div>
                </div>
            </div>
        `;

        const topicsDiv = document.getElementById('profile-topics');
        const tp = me.topics_progress || [];
        if (!tp.length) {
            topicsDiv.innerHTML = '<div class="empty-state">Hali test ishlanmagan</div>';
            return;
        }
        topicsDiv.innerHTML = tp.map(p => {
            const cls = p.accuracy >= 80 ? 'success' : (p.accuracy >= 50 ? 'warning' : 'danger');
            return `
            <div class="progress-item" onclick="goToTest(${p.topic_id})">
                <div class="progress-icon">${p.icon}</div>
                <div class="progress-info">
                    <div class="progress-name">${escapeHtml(p.topic_name)}</div>
                    <div class="progress-bar">
                        <div class="progress-bar-fill ${cls}" style="width: ${p.accuracy}%"></div>
                    </div>
                </div>
                <div class="progress-value">${p.accuracy}%</div>
            </div>
            `;
        }).join('');
    } catch (e) {
        toast('Profil yuklanmadi', 'error');
    }
}

// ===== TUTOR =====
function initTutor() {
    if (!currentUser) {
        api('/api/me').then(me => {
            currentUser = me;
            renderTutorAccess();
        }).catch(()=>{});
    } else {
        renderTutorAccess();
    }
}

function renderTutorAccess() {
    const isPremium = currentUser?.is_premium;
    document.getElementById('tutor-lock').style.display = isPremium ? 'none' : 'block';
    document.getElementById('tutor-container').style.display = isPremium ? 'flex' : 'none';

    if (isPremium) {
        const input = document.getElementById('tutor-input');
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendTutorMessage();
        });
        renderMathIn('.tutor-bubble');
    }
}

async function sendTutorMessage() {
    const input = document.getElementById('tutor-input');
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    input.disabled = true;
    haptic('medium');

    appendTutorMsg('user', text);

    // typing indicator
    const typingId = appendTutorMsg('ai', '<div class="tutor-typing"><span></span><span></span><span></span></div>', true);

    try {
        const result = await api('/api/tutor/chat', {
            method: 'POST',
            body: JSON.stringify({
                message: text,
                history: tutorHistory.slice(-8),
            }),
        });

        document.getElementById(typingId)?.remove();
        appendTutorMsg('ai', result.reply);

        tutorHistory.push({ role: 'user', content: text });
        tutorHistory.push({ role: 'assistant', content: result.reply });

        haptic('heavy');
    } catch (e) {
        document.getElementById(typingId)?.remove();
        if (e.status === 403) {
            appendTutorMsg('ai', '🔒 Tutor — premium funksiya. Premium ga o\'ting.');
        } else if (e.status === 503) {
            appendTutorMsg('ai', '⚠️ Tutor vaqtinchalik band. Keyinroq urinib ko\'ring.');
        } else {
            appendTutorMsg('ai', '❌ Xatolik: ' + e.message);
        }
    } finally {
        input.disabled = false;
        input.focus();
    }
}

let tutorMsgId = 0;
function appendTutorMsg(role, text, isHtml = false) {
    const container = document.getElementById('tutor-messages');
    const id = 'tutor-msg-' + (++tutorMsgId);
    const isAi = role === 'ai' || role === 'assistant';
    const div = document.createElement('div');
    div.id = id;
    div.className = `tutor-msg ${isAi ? 'tutor-msg-ai' : 'tutor-msg-user'}`;
    div.innerHTML = `
        <div class="tutor-avatar">${isAi ? '👨‍🏫' : '👤'}</div>
        <div class="tutor-bubble">${isHtml ? text : escapeHtml(text)}</div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;

    if (!isHtml) {
        renderMath(div.querySelector('.tutor-bubble'));
    }

    return id;
}

// ===== MOCK TEST =====
function initMock() {
    if (!currentUser) {
        api('/api/me').then(me => {
            currentUser = me;
            renderMockAccess();
        }).catch(()=>{});
    } else {
        renderMockAccess();
    }
}

function renderMockAccess() {
    const isPremium = currentUser?.is_premium;
    document.getElementById('mock-lock').style.display = isPremium ? 'none' : 'block';
    document.getElementById('mock-intro').style.display = isPremium ? 'block' : 'none';
}

async function startMockInWebApp() {
    haptic('medium');
    try {
        const data = await api('/api/mock/start', { method: 'POST' });
        mockState = {
            questions: data.questions,
            currentIdx: 0,
            answers: [],
            startedAt: Date.now(),
            timeLimit: data.time_minutes * 60 * 1000,
        };
        // Endi yo'qotiladigan ish bor — yopishdan oldin so'raymiz.
        yopishniTasdiqla(true);
        renderMockQuestion();
    } catch (e) {
        if (e.status === 403) {
            toast('Premium kerak', 'warning');
        } else {
            toast(e.message, 'error');
        }
    }
}

function renderMockQuestion() {
    if (!mockState) return;
    const q = mockState.questions[mockState.currentIdx];
    if (!q) {
        finishMock();
        return;
    }

    const elapsed = Date.now() - mockState.startedAt;
    const remaining = Math.max(0, mockState.timeLimit - elapsed);

    if (remaining <= 0) {
        finishMock(true);
        return;
    }

    const intro = document.getElementById('mock-intro');
    const progress = '▓'.repeat(mockState.currentIdx + 1) + '░'.repeat(mockState.questions.length - mockState.currentIdx - 1);

    intro.innerHTML = `
        <div class="test-header">
            <button class="btn-icon" onclick="confirmExitMock()">←</button>
            <div class="test-progress">
                <div class="test-progress-text">${mockState.currentIdx + 1}/${mockState.questions.length} — ${progress}</div>
                <div class="test-progress-bar"><div class="test-progress-fill" style="width:${(mockState.currentIdx + 1) * 10}%"></div></div>
            </div>
            <div class="test-timer" id="mock-timer">⏱ --:--</div>
        </div>
        <div class="test-topic">${q.topic_icon} ${escapeHtml(q.topic_name)}</div>
        <div class="test-question math" id="mock-question">${q.image_url
            ? `<img src="${q.image_url}" alt="Savol" style="max-width:100%;border-radius:8px">`
            : escapeHtml(q.question_text)}</div>
        <div class="test-options" id="mock-options">
            ${q.options.map(opt => `
                <button class="option-btn" onclick="selectMockAnswer('${opt.id}')">
                    <div class="option-letter">${opt.id}</div>
                    <div class="option-text">${escapeHtml(opt.text)}</div>
                </button>
            `).join('')}
        </div>
        <button class="btn btn-ghost btn-full" style="margin-top:16px;" onclick="finishMock(false)">🏁 Yakunlash</button>
    `;

    renderMath(document.getElementById('mock-question'));
    setTimeout(() => {
        document.querySelectorAll('#mock-options .option-text').forEach(el => {
            el.innerHTML = el.textContent;
            renderMath(el);
        });
    }, 10);

    updateMockTimer();
    if (!mockState.timer) {
        mockState.timer = setInterval(updateMockTimer, 1000);
    }
}

function updateMockTimer() {
    if (!mockState) return;
    const remaining = Math.max(0, mockState.timeLimit - (Date.now() - mockState.startedAt));
    const mins = Math.floor(remaining / 60000);
    const secs = Math.floor((remaining % 60000) / 1000);
    const el = document.getElementById('mock-timer');
    if (el) el.textContent = `⏱ ${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;

    if (remaining <= 0) {
        clearInterval(mockState.timer);
        finishMock(true);
    }
}

function selectMockAnswer(optionId) {
    if (!mockState) return;
    haptic('medium');
    const q = mockState.questions[mockState.currentIdx];
    mockState.answers.push({ test_id: q.test_id, selected: optionId });
    mockState.currentIdx += 1;
    renderMockQuestion();
}

function confirmExitMock() {
    if (confirm('Mock test\'ni to\'xtatishni xohlaysizmi? Joriy natija saqlanadi.')) {
        finishMock(false);
    }
}

async function finishMock(timeOut = false) {
    if (!mockState) return;
    if (mockState.timer) clearInterval(mockState.timer);
    // Variant yakunlandi — yopish tasdig'i endi keraksiz.
    yopishniTasdiqla(false);

    const elapsed = Math.floor((Date.now() - mockState.startedAt) / 1000);

    try {
        const result = await api('/api/mock/submit', {
            method: 'POST',
            body: JSON.stringify({
                answers: mockState.answers,
                elapsed_seconds: elapsed,
            }),
        });

        renderMockResult(result, timeOut);
    } catch (e) {
        toast('Natija olib bo\'lmadi: ' + e.message, 'error');
    } finally {
        mockState = null;
    }
}

function renderMockResult(result, timeOut) {
    const intro = document.getElementById('mock-intro');
    let emoji, grade;
    if (result.score_percent >= 90) { emoji = '🏆'; grade = "A'lo"; }
    else if (result.score_percent >= 75) { emoji = '🥇'; grade = 'Yaxshi'; }
    else if (result.score_percent >= 60) { emoji = '🥈'; grade = 'Qoniqarli'; }
    else if (result.score_percent >= 40) { emoji = '🥉'; grade = 'Yetarli'; }
    else { emoji = '📚'; grade = 'Mashq qiling'; }

    const mins = Math.floor(result.elapsed_seconds / 60);
    const secs = result.elapsed_seconds % 60;

    intro.innerHTML = `
        <div class="result-card">
            <div class="result-emoji">${emoji}</div>
            <div class="result-title">${timeOut ? '⏰ Vaqt tugadi!' : 'Mock Test yakunlandi'}</div>
            <div class="result-score">${result.correct}/${result.total}</div>
            <div class="result-accuracy">${result.score_percent}% — ${grade}</div>
            <div class="result-stats">
                <div class="result-stat">
                    <div class="result-stat-value">${result.score_percent}%</div>
                    <div class="result-stat-label">Natija foizi</div>
                </div>
                <div class="result-stat">
                    <div class="result-stat-value">${mins}:${String(secs).padStart(2, '0')}</div>
                    <div class="result-stat-label">Sarflangan vaqt</div>
                </div>
            </div>

            ${result.by_topic && result.by_topic.length ? `
            <div style="text-align:left;margin:20px 0;">
                <h3 style="margin-bottom:10px;font-size:16px;">📊 Mavzular bo'yicha:</h3>
                ${result.by_topic.map(t => `
                    <div class="progress-item" style="margin-bottom:6px;">
                        <div class="progress-icon">${t.icon}</div>
                        <div class="progress-info">
                            <div class="progress-name">${escapeHtml(t.name)}</div>
                            <div class="progress-bar">
                                <div class="progress-bar-fill ${t.accuracy >= 70 ? 'success' : (t.accuracy >= 40 ? 'warning' : 'danger')}" style="width:${t.accuracy}%"></div>
                            </div>
                        </div>
                        <div class="progress-value">${t.correct}/${t.total}</div>
                    </div>
                `).join('')}
            </div>` : ''}

            <button class="btn btn-primary btn-full" onclick="startMockInWebApp()">🔁 Yangi Mock Test</button>
            <button class="btn btn-ghost btn-full" onclick="navigate('tutor')">👨‍🏫 Tutor bilan tahlil</button>
            <button class="btn btn-ghost btn-full" onclick="navigate('home')">🏠 Bosh sahifa</button>
        </div>
    `;
}

// ===== Theme & Settings =====
function toggleTheme() {
    haptic('light');
    const cur = document.documentElement.dataset.theme || 'auto';
    const next = cur === 'auto' ? 'dark' : (cur === 'dark' ? 'light' : 'auto');
    document.documentElement.dataset.theme = next;
    document.getElementById('theme-value').textContent = next.charAt(0).toUpperCase() + next.slice(1);
    localStorage.setItem('theme', next);
    uzSxema();
    toast(`Mavzu: ${next === 'auto' ? 'Telegram bo‘yicha' : next === 'dark' ? 'qorong‘i' : 'yorug‘'}`);
}

function openAdmin() {
    if (tg) {
        tg.openTelegramLink('https://t.me/uzzehnadmin1');
    } else {
        window.open('https://t.me/uzzehnadmin1', '_blank');
    }
}

function showAbout() {
    openModal(`
        <h2 style="margin-bottom:16px;">🎓 USTOZ</h2>
        <p style="margin-bottom:12px;line-height:1.7;">
            Milliy Sertifikat va DTM imtihonlariga tayyorlanish uchun professional o'qish platformasi.
        </p>
        <div style="background:var(--tg-secondary-bg);padding:14px;border-radius:14px;margin-bottom:12px;">
            <div><b>👨‍💼 Admin:</b> UZZEHN admin</div>
            <div><b>📱 Telegram:</b> <a href="https://t.me/uzzehnadmin1" target="_blank">@uzzehnadmin1</a></div>
            <div><b>📞 Telefon:</b> +998 50 807 92 77</div>
        </div>
        <div style="font-size:13px;color:var(--tg-hint);">
            Versiya: 1.0<br>
            © 2026 USTOZ
        </div>
    `);
}

var SOZLAMA = { bot: '', admin: '' };   // 01.12.2026: `let` window.SOZLAMA ni bermasdi (ekranda «kuniga — ta test»)

async function sozlamaOl() {
    try { SOZLAMA = await api('/api/sozlama') || SOZLAMA; } catch (e) {}
}

function showPremium() {
    haptic('medium');
    // Bot nomi serverdan olinadi. Ilgari bu yerda BOSHQA botning manzili
    // qotirib yozilgan edi (`vdeostryuzbot`) — «Premium olish» begona
    // botni ochib yuborardi.
    const bot = SOZLAMA.bot || 'uzzehn_bot';
    const link = `https://t.me/${bot}?start=premium`;
    if (tg && tg.openTelegramLink) {
        try { tg.openTelegramLink(link); return; } catch(e) {}
    }
    if (tg) {
        try { tg.close(); return; } catch(e) {}
    }
    window.location.href = link;
}

function openTelegramBot() {
    const link = `https://t.me/${SOZLAMA.bot || 'uzzehn_bot'}`;
    if (tg && tg.openTelegramLink) {
        try { tg.openTelegramLink(link); return; } catch(e) {}
    }
    window.location.href = link;
}

function openBotMock() {
    if (tg) {
        try {
            tg.close();
        } catch(e) {}
    }
}

// ===== Utils =====
function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// ===== INIT =====
document.addEventListener('DOMContentLoaded', () => {
    // Restore theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.dataset.theme = savedTheme;
        const el = document.getElementById('theme-value');
        if (el) el.textContent = savedTheme.charAt(0).toUpperCase() + savedTheme.slice(1);
    }
    uzSxema();

    sozlamaOl();      // bot nomi va admin manzili serverdan
    loadHome();
    checkAdmin();     // admin bo'lsa — 👑 tugmasi ko'rinadi
});

// Expose globally for inline onclick
window.navigate = navigate;
window.admTab = admTab;
window.admRenderTopics = admRenderTopics;
window.admLoadUsers = admLoadUsers;
window.admLoadUsersDebounced = admLoadUsersDebounced;
window.goHome = goHome;
window.goToTest = goToTest;
window.selectAnswer = selectAnswer;
window.nextQuestion = nextQuestion;
window.finishSession = finishSession;
window.exitTest = exitTest;
window.haptic = haptic;
window.sendTutorMessage = sendTutorMessage;
window.startMockInWebApp = startMockInWebApp;
window.selectMockAnswer = selectMockAnswer;
window.finishMock = finishMock;
window.confirmExitMock = confirmExitMock;
window.toggleTheme = toggleTheme;
window.openAdmin = openAdmin;
window.showAbout = showAbout;
window.showPremium = showPremium;
window.openBotMock = openBotMock;
window.loadNextTest = loadNextTest;
window.loadAllTopics = loadAllTopics;
window.loadLeaderboard = loadLeaderboard;

/* ═══════════════════════ ADMIN (Mini App) ═══════════════════════ */

let ADM = { topics: [], loaded: false, tab: 'dash' };

async function checkAdmin() {
    try {
        const r = await api('/api/admin/check');
        if (r && r.is_admin) {
            // Admin yorlig'i pastki paneldan Menyu ichiga ko'chdi:
            // pastda endi atigi to'rt tugma bor (botdagidek).
            const btn = document.getElementById('menyu-admin');
            if (btn) btn.style.display = '';
        }
        // Tahlil — mutaxassisga ham ochiq (u admin emas).
        if (r && (r.is_admin || r.role === 'mutaxassis' || r.is_expert)) {
            const t = document.getElementById('menyu-tahlil');
            if (t) t.style.display = '';
        }
    } catch (e) { /* admin emas — jim */ }
}

function admTab(tab) {
    ADM.tab = tab;
    document.querySelectorAll('.adm-tab').forEach(t =>
        t.classList.toggle('active', t.dataset.tab === tab));
    document.querySelectorAll('.adm-pane').forEach(p => p.classList.remove('active'));
    const pane = document.getElementById('adm-' + tab);
    if (pane) pane.classList.add('active');
    haptic('light');
    if (tab === 'topics' && !ADM.topics.length) loadTopicsTable();
    if (tab === 'users') admLoadUsers();
}

async function loadAdmin() {
    try {
        const d = await api('/api/admin/overview');
        renderCards(d);
        renderChart(d.activity || []);
        renderCoverage(d.content || {});
    } catch (e) {
        // Sabab aniq aytilsin: «admin emassiz?» degan taxmin bilan
        // odam nima qilishini bilmaydi. 403 — huquq yo'q, qolgani —
        // haqiqiy nosozlik va qayta urinib ko'rish mumkin.
        document.getElementById('adm-cards').innerHTML = bosEkran(
            e.status === 403 ? '🔒' : '⚠️',
            e.status === 403 ? "Bu bo'lim adminlar uchun"
                             : "Ma'lumot yuklanmadi",
            e.status === 403 ? '' : escapeHtml(e.message),
            e.status === 403 ? '' : 'loadAdmin()');
    }
}

function renderCards(d) {
    const p = d.people || {}, c = d.content || {};
    const card = (icon, val, label, cls) =>
        `<div class="adm-card ${cls || ''}"><div class="adm-card-ico">${icon}</div>
         <div class="adm-card-val">${val}</div><div class="adm-card-lbl">${label}</div></div>`;
    document.getElementById('adm-cards').innerHTML =
        card('👥', p.users || 0, 'Foydalanuvchi') +
        card('🎓', p.members || 0, "Kurs a'zosi", 'gold') +
        card('📊', p.active_day || 0, 'Bugun faol') +
        card('📅', p.active_week || 0, 'Hafta faol') +
        card('🎬', `${c.with_video || 0}/${c.topics || 0}`, 'Videosi bor') +
        card('🧪', `${c.with_test || 0}/${c.topics || 0}`, 'Testi bor') +
        (p.alerts ? card('🆘', p.alerts, 'Yordam kutmoqda', 'warn') : '') +
        (p.experts ? card('🎬', p.experts, 'Mutaxassis') : '');
}

function renderChart(series) {
    const el = document.getElementById('adm-chart');
    if (!series.length) { el.innerHTML = '<div class="empty-state">Ma\'lumot yo\'q</div>'; return; }
    const max = Math.max(1, ...series.map(s => s.count));
    el.innerHTML =
        '<div class="chart-bars">' +
        series.map(s => {
            const h = Math.round(s.count / max * 100);
            return `<div class="chart-col" title="${s.date}: ${s.count}">
                      <div class="chart-bar" style="height:${Math.max(h, 3)}%"></div>
                      <div class="chart-x">${s.date.slice(0, 2)}</div>
                    </div>`;
        }).join('') + '</div>' +
        `<div class="chart-note">Eng yuqori: <b>${max}</b> javob/kun</div>`;
}

function renderCoverage(c) {
    const bar = (label, done, total, color) => {
        const pct = total ? Math.round(done / total * 100) : 0;
        return `<div class="cov-row">
            <div class="cov-lbl">${label}<span>${done}/${total} · ${pct}%</span></div>
            <div class="cov-track"><div class="cov-fill" style="width:${pct}%;background:${color}"></div></div>
        </div>`;
    };
    document.getElementById('adm-coverage').innerHTML =
        bar('🎬 Video', c.with_video || 0, c.topics || 0, 'linear-gradient(90deg,#ffd15c,#f5a623)') +
        bar('🧪 Test', c.with_test || 0, c.topics || 0, 'linear-gradient(90deg,#5bd06a,#2fa845)') +
        `<div class="cov-sum">📖 ${c.subtopics || 0} qism mavzu · ${c.videos || 0} video · ${c.tests || 0} savol</div>`;
}

async function loadTopicsTable() {
    const t = document.getElementById('adm-ttable');
    t.innerHTML = '<tr><td>Yuklanmoqda…</td></tr>';
    try {
        ADM.topics = await api('/api/admin/topics');
        admRenderTopics();
    } catch (e) {
        // «Xato» degan bitta so'z hech narsa aytmaydi: admin nima
        // bo'lganini ham, nima qilishini ham bilmaydi.
        t.innerHTML = `<tr><td>${bosEkran('⚠️', 'Jadval yuklanmadi',
            escapeHtml(e.message), 'loadTopicsTable()')}</td></tr>`;
    }
}

function admRenderTopics() {
    const q = (document.getElementById('adm-tsearch').value || '').toLowerCase();
    const f = document.getElementById('adm-tfilter').value;
    let rows = ADM.topics;
    if (q) rows = rows.filter(r => (r.topic + ' ' + r.section).toLowerCase().includes(q));
    if (f === 'none') rows = rows.filter(r => r.status === 'none');
    if (f === 'ok') rows = rows.filter(r => r.status === 'ok');
    if (f === 'notest') rows = rows.filter(r => !r.tests);

    const mark = s => s === 'ok' ? '🟩' : (s === 'partial' ? '🟨' : '⬜');
    let html = `<thead><tr><th>#</th><th>Mavzu</th><th>Qism</th><th>Vid</th><th>Test</th></tr></thead><tbody>`;
    let cur = null;
    rows.forEach(r => {
        if (r.section_no !== cur) {
            cur = r.section_no;
            html += `<tr class="adm-sec"><td colspan="5">${r.section_no}. ${admEsc(r.section)}</td></tr>`;
        }
        html += `<tr><td>${r.section_no}</td><td class="adm-topic">${admEsc(r.topic)}</td>
                 <td>${r.subs}</td><td>${mark(r.status)}</td><td>${r.tests}</td></tr>`;
    });
    html += '</tbody>';
    document.getElementById('adm-ttable').innerHTML = html;
    if (!rows.length) document.getElementById('adm-ttable').innerHTML =
        '<tr><td class="empty-state">Topilmadi</td></tr>';
}

let _uTimer = null;
function admLoadUsersDebounced() {
    clearTimeout(_uTimer);
    _uTimer = setTimeout(admLoadUsers, 400);
}

async function admLoadUsers() {
    const t = document.getElementById('adm-utable');
    t.innerHTML = '<tr><td>Yuklanmoqda…</td></tr>';
    const q = document.getElementById('adm-usearch').value || '';
    const f = document.getElementById('adm-ufilter').value;
    try {
        const rows = await api(`/api/admin/users?q=${encodeURIComponent(q)}&filter=${f}`);
        if (!rows.length) { t.innerHTML = '<tr><td class="empty-state">Topilmadi</td></tr>'; return; }
        let html = `<thead><tr><th>Ism</th><th>Holat</th><th>Coin</th><th>Javob</th><th>Oxirgi</th></tr></thead><tbody>`;
        rows.forEach(u => {
            const tag = u.member ? '🎓' : (u.role === 'expert' ? '🎬' : (u.role === 'admin' ? '👑' : '🆓'));
            const uname = u.username ? '@' + admEsc(u.username) : `<span class="muted">${u.tg_id}</span>`;
            html += `<tr><td><b>${admEsc(u.name)}</b><br><span class="adm-sub">${uname}</span></td>
                     <td>${tag}${u.until ? '<br><span class="adm-sub">' + u.until + '</span>' : ''}</td>
                     <td>${u.xp}</td><td>${u.attempts}</td>
                     <td><span class="adm-sub">${u.last || '—'}</span></td></tr>`;
        });
        t.innerHTML = html + '</tbody>';
    } catch (e) {
        t.innerHTML = `<tr><td>${bosEkran('⚠️', "Ro'yxat yuklanmadi",
            escapeHtml(e.message), 'loadUsersTable()')}</td></tr>`;
    }
}

function admEsc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g,
        c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

// ===== MENYU =====
// Botdagi «⚙️ Menyu» bilan bir xil tarkib. Aloqa manzili QO'LDA
// yozilmaydi: `/api/sozlama` dan olinadi — ilgari JS ichida qotirilgan
// nom boshqa botga ishora qilgan hodisa bo'lgan.
function loadMenyu() {
    const box = document.getElementById('menyu-yordam');
    if (!box) return;
    const admin = (SOZLAMA && SOZLAMA.admin) ? SOZLAMA.admin : '';
    box.innerHTML = admin
        ? `<p>Savol bo'lsa yozing: <a href="https://t.me/${admin}" target="_blank">@${admin}</a></p>`
        : `<p>Savol bo'lsa botga yozing.</p>`;
}

// ===== BO'SH VA XATO EKRANLAR =====
//
// Ilgari har joyda boshqacha edi: bir yerda «Xato», boshqasida
// «Yuklanmadi», uchinchisida bo'sh jadval. Odam nima bo'lganini ham,
// nima qilishini ham bilmasdi. Endi bitta ko'rinish: belgi, sabab,
// izoh va (agar berilsa) «Qayta urinish» tugmasi.
function bosEkran(belgi, sarlavha, izoh = '', qayta = '') {
    return `
        <div class="empty-state">
            <div class="empty-emoji">${belgi}</div>
            <div><b>${sarlavha}</b></div>
            ${izoh ? `<div style="margin:8px 0;font-size:13px;opacity:.75">${izoh}</div>` : ''}
            ${qayta ? `<button class="btn btn-ghost btn-small" onclick="${qayta}">🔄 Qayta urinish</button>` : ''}
        </div>`;
}



// ===== MUTAXASSIS TAHLILI =====
//
// Botdagi «Kim oqsayapti» va «Zaif savollar» kesimlari. Telegram
// xabarida ular uzun matn bo'lib chiqadi va o'ntadan keyin o'qib
// bo'lmaydi; bu yerda esa jadval — telefonda ancha qulay.

let TAHLIL_TAB = 'oqsayotganlar';

function tahlilTab(tab) {
    TAHLIL_TAB = tab;
    document.querySelectorAll('#tahlil-root').forEach(() => {});
    document.querySelectorAll('.page-tahlil .adm-tab').forEach(t =>
        t.classList.toggle('active', t.dataset.tab === tab));
    loadTahlil();
}

function tahlilBelgi(foiz) {
    if (foiz < 40) return '🔴';
    if (foiz < 60) return '🟡';
    return '🟢';
}

async function loadTahlil() {
    const root = document.getElementById('tahlil-root');
    if (!root) return;
    root.innerHTML = '<div class="skeleton-loader"></div>';

    const yol = TAHLIL_TAB === 'savollar'
        ? '/api/tahlil/zaif-savollar'
        : '/api/tahlil/oqsayotganlar';
    let r;
    try {
        r = await api(yol);
    } catch (e) {
        // Xato ekranida SABAB va keyingi qadam bo'lsin: quruq «Xato»
        // o'quvchiga ham, xodimga ham hech narsa aytmaydi.
        root.innerHTML = bosEkran(
            e.status === 403 ? '🔒' : '⚠️',
            e.status === 403 ? 'Bu bo\'lim mutaxassis va admin uchun'
                             : 'Ma\'lumot olinmadi',
            e.status === 403 ? '' : escapeHtml(e.message),
            'loadTahlil()');
        return;
    }

    if (TAHLIL_TAB === 'savollar') {
        if (!r.savollar || !r.savollar.length) {
            root.innerHTML = bosEkran('✅', 'Zaif savol topilmadi',
                'Savol kamida 5 marta ishlanganda hisobga olinadi — '
                + 'o\'quvchilar ko\'paygach ro\'yxat to\'ladi.');
            return;
        }
        const sarlavha = r.shubhali
            ? `<div class="card">🛑 <b>${r.shubhali} ta</b> savolda kalit
               xato bo'lishi mumkin — tekshirish kerak.</div>`
            : '';
        root.innerHTML = sarlavha + r.savollar.map(q => `
            <div class="tahlil-qator">
                <div class="tahlil-bosh">
                    <span>${q.shubhali ? '🛑' : tahlilBelgi(q.foiz)}
                          <code>#${q.id}</code></span>
                    <b>${q.foiz}%</b>
                </div>
                <div class="tahlil-izoh">${escapeHtml(q.mavzu)} ·
                     ${q.togri}/${q.urinish}</div>
                <div class="tahlil-matn">${escapeHtml(q.savol)}</div>
            </div>`).join('');
        return;
    }

    if (!r.oquvchilar || !r.oquvchilar.length) {
        root.innerHTML = bosEkran('✅', 'Oqsayotgan o\'quvchi yo\'q',
            'Mavzu kamida 3 marta ishlanganda va natija 60% dan past '
            + 'bo\'lganda ro\'yxatga tushadi.');
        return;
    }
    root.innerHTML = `<div class="card">${escapeHtml(r.fan)} ·
            <b>${r.oquvchi_soni}</b> o'quvchi · ${r.qator_soni} zaif mavzu</div>`
        + r.oquvchilar.map(o => `
            <div class="tahlil-qator">
                <div class="tahlil-bosh">
                    <b>${escapeHtml(o.ism)}</b><code>${o.tg_id}</code>
                </div>
                ${o.mavzular.map(m => `
                    <div class="tahlil-izoh">
                        ${tahlilBelgi(m.foiz)} ${escapeHtml(m.mavzu)} —
                        <b>${m.foiz}%</b> (${m.togri}/${m.urinish})
                    </div>`).join('')}
            </div>`).join('');
}
