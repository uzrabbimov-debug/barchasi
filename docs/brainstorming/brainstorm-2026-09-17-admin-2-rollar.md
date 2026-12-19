# Brainstorm: Admin 2.0 — rollar, ekspert, video, sotuv, yordam so'rovi (PROMPT 4)

**Date**: 2026-09-17
**Type**: Project-related
**Git**: `ish/2026-09-04-tuzatishlar` @ `ad83e1f`

---

## Topic Overview
Staff/admin qismini bitta kanonik kirish nuqtasi va fanga izolyatsiyalangan rollarga keltirish:
bosh admin, mutaxassis, video admin, sotuv admin + o'quvchi → mutaxassisdan yordam workflowi.
Faqat LOCAL. Deploy yo'q.

---

## Context — prompt taxmini vs real kod

PROMPT 1–3 completion reportlari repoda yo'q; source of truth = kod.

| Taxmin | Real holat |
|---|---|
| `has_premium_access(user, subject)` bor | Yo'q. `is_premium` (`bot/services/oquv/test_engine.py:36`) faqat legacy `users.premium_until/premium_subject_id` ni o'qiydi. `user_subject_subscriptions` bor (32 qator) va `obuna._eski_maydonlarni_yangila` legacy maydonga faqat uzaytirib sinxronlaydi |
| Yagona avtorizatsiya qatlami | Ikki tizim: `users.role` (`rollar.py`, barcha grant yo'llari shu yerga yozadi) va `staff_roles`/`staff_subject_permissions` (`huquq.py`, yangi panellar o'qiydi, bot yozmaydi) → drift |
| Bitta admin entry kerak | `/admin`, `/panel`, `/panel2`, 👑 Admin → `admin_menyu` (asosiy); `admin.py`/`admin_panel.py` soyada; `/admin_pro` legacy; `/sotuvlar` ikki marta; `rejim.py` rol tanlash |
| Attempt/session modeli | Sessiya jadvali yo'q; `test_attempts` har javob uchun; `user_topic_progress.consecutive_fails` faqat hisoblagich |
| Help request yo'q | `mentor_alerts` bor (avto, <50%, `ADMIN_IDS` ga DM) |
| Video versioning | Yo'q; yangi yuklashda eskisi `is_published=False`; `avid:clear` hard delete |
| Content correction | Jadval yo'q; `expert_flow.py` `Lesson.example_question/answer` ni to'g'ridan-to'g'ri o'zgartiradi (13-bandga zid) |
| Audit log | `admin_audit_log` bor, faqat view/deny uchun yoziladi |
| Tarix kunlik target | Alohida yo'q; `KUNLIK_NORMA=100` hamma fanga |
| 55 kunlik plan | `premium.py:26 PACKAGES["prem_55d"]` + `tariffs.prem_55d` — ikki joyda |
| users.last_name | Yo'q; `customers.last_name` bor |

Fan id: 1 matematika, 4 fizika, 5 tarix (hardcode tarqoq).

---

## Key Questions Explored
- Rol uchun qaysi manba kanonik?
- Premium huquqini qaysi manba hal qiladi?
- "3 urinish <80%" qanday ishonchli sanaladi?
- Help request yangi jadvalmi yoki mavjudini kengaytirishmi?
- Bir fanda ko'p ekspert bo'lsa kimga boradi?
- Video versiyalari qayerda?
- Sprint hajmi.

---

## Ideas & Options Discussed

### Rol manbasi
- **staff_roles kanonik** ✅ — `huquq.py` orqali grant/revoke, `users.role` compat uchun sinxron; mavjud rollar backfill.
- users.role kanonik — ko'p fan/ko'p rolni ifodalay olmaydi.

### Premium manbasi
- **Obunalar jadvali kanonik** ✅ — `has_premium_access` → `user_subject_subscriptions`; legacy fallback faqat o'tish davri; `/ber` va revoke shu servisga.
- Ikkalasi teng — revoke qilingan obuna legacy orqali ochiq qolish xavfi.

### 3 urinish
- **Yangi `topic_test_runs` jadvali** ✅ — mavzu testi tugaganda bitta qator (foiz, javoblar). Retroaktiv emas.
- `test_attempts` dan run tiklash (30 daq tanaffus) — taxminiy.
- `consecutive_fails ≥ 3` — tarixsiz, ikki joyda oshadi.

### Help request
- **`mentor_alerts` kengaytirish** ✅ — `source`, `subject_id`, `resolved_by`, `resolved_at`, ochiq so'rovga partial unique index.
- Yangi `help_requests` — parallel tizim.

### Ko'p ekspert
- **Hammasiga yuborish, birinchi yopgan yopadi** ✅.
- Claim modeli — keyinroq kerak bo'lsa.

### Video
- **`lessons.version` + `uploaded_by`**, faol = `is_published=1`, soft deactivate ✅.
- Alohida versions jadvali — dublikat.

### Tarix signali
- **Mavjud `KUNLIK_NORMA`** sozlamaga chiqariladi ✅.

---

## Conclusions
1. `staff_roles` kanonik; `users.role` compat-sinxron; grant/revoke faqat servis orqali + audit.
2. `has_premium_access(user_id, subject_id)` obunalar jadvaliga asoslanadi; `is_premium` unga delegat.
3. `topic_test_runs` — 3 urinish <80% trigger manbasi (faqat Matematika/Fizika).
4. `mentor_alerts` help request sifatida kengaytiriladi; dublikatdan unique index himoya qiladi.
5. Fan ekspertlari hammasiga xabar; birinchi resolve yopadi; boshqa fan ekspertiga DENY.
6. `lessons.version` bilan versioning; hard delete yo'q; arxiv transport sozlanadigan, testda fake.
7. Content correction uchun yangi `content_proposals` (old/proposed value, status DRAFT/PENDING/APPROVED/REJECTED); `expert_flow` dagi to'g'ridan-to'g'ri tahrir proposalga o'tkaziladi.
8. `admin_audit_log` barcha kritik amallar uchun append-only ishlatiladi.
9. 55 kunlik muddat `tariffs.prem_55d` dan o'qiladi (bitta manba).
10. Hajm: A–I to'liq, har bosqichdan keyin pytest, oxirida completion report, deploy yo'q.

---

## Action Items
- [ ] A. Kanonik admin entry + rolga xos home
- [ ] B. Xodim boshqaruvi (staff_roles, confirm, audit)
- [ ] C. Ekspert analitika/kontent ruxsatlari
- [ ] D. Content correction approval
- [ ] E. Help request workflow
- [ ] F. Video admin/versioning
- [ ] G. Sotuv/obunalar (`has_premium_access`)
- [ ] H. Excel/audit
- [ ] I. To'liq regressiya
