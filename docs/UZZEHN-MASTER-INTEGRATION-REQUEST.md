# UZZEHN — MASTER INTEGRATION, CONSOLIDATION & FINAL LOCAL QA
# PROMPT 1 + PROMPT 2 + PROMPT 5 + PROMPT 6 + ADMIN 2.0
# REVIEWER FINDINGS + LEARNING ENGINE + SECURITY + UX
#
# MUHIM:
# Bu oddiy yangi feature sprint emas.
# Bu parallel worktree/branchlarda bajarilgan ishlarni tekshirish,
# semantic merge qilish, yetishmagan kritik qismlarni tugatish va
# UZZEHN uchun BIRTA canonical local release candidate yaratish vazifasi.

============================================================
0. ENG MUHIM QOIDA — PRODUCTIONGA TEGMA
============================================================

FAQAT LOCAL.

QAT’IYAN TAQIQLANADI:

- SSH
- SCP
- rsync
- production server
- production DB
- production migration
- production .env
- production webhook
- production bot token
- real Telegram userlarga message
- real expert/adminlarga report
- production archive channel
- systemctl
- restart
- deploy
- full_update.sh
- server_update.sh
- make_deploy.py
- production feature flaglarni yoqish
- production scheduler
- push/deploy automation

Bu vazifa tugagach ham PRODUCTIONGA DEPLOY QILMA.

Natija:
LOCAL RELEASE CANDIDATE.

============================================================
1. VAZIFANING ASOSIY MAQSADI
============================================================

UZZEHN ustida bir nechta parallel sessiya/worktree ishlagan.

Har biri alohida yaxshi natija bergan, lekin ular bir xil bazadan
parallel ajralgan.

Hozirgi vazifa:

PROMPT 1
+
PROMPT 2
+
PROMPT 5
+
PROMPT 6
+
Admin 2.0 plan/reviewer findings

ni BIRTA canonical codebasega xavfsiz birlashtirish.

Bu:

"git merge qilib conflict markerlarni yo‘qotish"

emas.

Bu:

SEMANTIC INTEGRATION.

Har bir conflicting faylda har ikkala/uchala sprintning maqsadini
saqlash kerak.

============================================================
2. MA’LUM BASELINE
============================================================

Known common historical base:

ad83e1f

PROMPT 1:
repository/recovery/audit foundation.

PROMPT 2:
branch:
prompt2/core-foundation

worktree:
.claude/worktrees/prompt2-core

PROMPT 2 ishining katta qismi commit qilinmagan bo‘lishi mumkin.

Known report:

docs/UZZEHN-PROMPT2-COMPLETION-2026-09-17.md

PROMPT 5:

branch:
prompt5/learning-intelligence

worktree:
.claude/worktrees/prompt5-li

report:
docs/prompt5-learning-intelligence-hisobot.md

PROMPT 6:

branch:
prompt6/ux-ui

worktree:
.claude/worktrees/prompt6-ux

known local commit:
7827598

PROMPT 6 common base:
ad83e1f

Admin 2.0 planning:

tasks/task-2026-09-17-admin-2-rollar/

including:

tech-decomposition-admin-2-rollar.md
plan-review-admin-2-rollar.md
architecture-review-admin-2-rollar.md
splitting-decision.md

brainstorm:

docs/brainstorming/brainstorm-2026-09-17-admin-2-rollar.md

Learning-engine reviewer material:

tasks/task-2026-09-17-learning-engine-2/

Inspect ALL existing reviewer/planning files before implementation.

Do not assume this prompt's summary is more accurate than real code.

REAL CODE + REPORTS + REVIEWER DOCUMENTS = SOURCE OF TRUTH.

============================================================
3. BIRINCHI ISH — HECH NARSANI O‘ZGARTIRMA
============================================================

Avval read-only audit.

Run/inspect:

git status
git branch
git log --oneline --decorate
git worktree list
git diff

Har relevant worktree uchun:

- branch
- HEAD
- staged files
- unstaged files
- untracked files
- changed file list

aniqla.

PROMPT 2, 5, 6 bir-birining ustiga qurilgan deb TAXMIN QILMA.

Known situation:
ularning kamida bir qismi ad83e1f dan parallel ajralgan.

============================================================
4. PARALLEL SESSION SAFETY
============================================================

Boshqa Claude/Codex sessiyalar ishlayotgan bo‘lishi mumkin.

ACTIVE worktree ichida ko‘r-ko‘rona edit qilma.

Avval:

- worktree recent mtime;
- git status;
- lock/session evidence;
- current uncommitted changes

tekshir.

Boshqa sessiyaning uncommitted ishini overwrite qilma.

git reset --hard QILMA.
git clean QILMA.
force checkout QILMA.
untracked source filelarni o‘chirma.

============================================================
5. RECOVERY CHECKPOINT
============================================================

Integratsiyadan oldin:

- relevant git refs;
- difflar;
- untracked source;
- local DB

uchun recovery checkpoint yarat.

SQLite bo‘lsa:
SQLite backup API bilan nusxa ol.

Tekshir:

PRAGMA quick_check;
PRAGMA integrity_check;
PRAGMA foreign_key_check;

Existing known orphan bo‘lsa:
yangi migration sabab paydo bo‘lgan deb noto‘g‘ri xulosa qilma.

============================================================
6. INTEGRATION BRANCH
============================================================

Existing worktreelardan birini integratsiya maydoni sifatida buzma.

Alohida canonical integration branch/worktree yarat.

Masalan:

integration/uzzehn-local-rc

va:

.claude/worktrees/uzzehn-integration

Exact naming conflict bo‘lsa xavfsiz alternativ tanla.

============================================================
7. DEPENDENCY ORDER
============================================================

Semantic integration tartibi:

PROMPT 1 BASE
↓
PROMPT 2 SECURITY FOUNDATION
↓
PROMPT 5 LEARNING INTELLIGENCE + CRITICAL LEARNING FIXES
↓
PROMPT 6 UX / MINI APP 2.0
↓
ADMIN 2.0
↓
FINAL LOCAL QA

Bu tartibni sababsiz o‘zgartirma.

============================================================
8. PROMPT 1 — FOUNDATIONNI SAQLA
============================================================

Prompt 1 da:

.gitignore recovery
required __init__.py
migrations/_zaxira.py
bot/services/kontent
tools/fanlar
tools/rasm

kabi runtime source tracking tuzatilgan.

Bu fixlar yo‘qolmasin.

Secrets/content/database files tasodifan gitga kirmasin.

============================================================
9. PROMPT 2 — AVVAL UNI CANONICAL QIL
============================================================

PROMPT 2 security foundationni integration branchga olib kel.

Canonical chain konseptual:

huquq.hal_qil()
→ vakolat.py
→ resurs_fani.py

Real implementationni inspect qil.

Saqlanishi shart:

- semantic permissions;
- canonical role resolution;
- staff subject isolation;
- resource subject from DB;
- callback subjectga ishonmaslik;
- inactive subject denial;
- premium subject isolation;
- Mini App/API authorization;
- stale callback protection;
- FSM subject-switch cleanup;
- HMAC question ticket;
- answer-key leakage protection;
- subject policy seam.

============================================================
10. ROLE SOURCE OF TRUTH
============================================================

users.role
va
staff_roles/staff_subject_permissions

mustaqil parallel authority bo‘lib qolmasin.

PROMPT 2 da qurilgan canonical compatibility modelni saqla.

Legacy users.role:
compatibility bo‘lishi mumkin.

Lekin mustaqil authorization bypass emas.

============================================================
11. SEMANTIC PERMISSIONS
============================================================

At least:

can_view_subject
can_manage_video
can_manage_sales
can_view_student_analytics
can_edit_content
can_manage_staff
can_export
can_broadcast

yoki real code'dagi equivalent.

UI button yashirish SECURITY emas.

Backend ham tekshirishi shart.

============================================================
12. SUBJECT ISOLATION
============================================================

Student/staff/premium/data:

Math
Physics
History

o‘rtasida oqmasin.

Resource subject:
callbackdan emas,
real resource/database relationshipdan olinishi afzal.

Forged subject_id:
DENY.

============================================================
13. PREMIUM — CANONICAL
============================================================

PROMPT 2 dagi:

premium_huquqi.py

yoki equivalent canonical service saqlansin.

Bot
Mini App
direct API
legacy flows

bir xil access qarorini olsin.

Math Premium:
Physics Premiumni ochmasin.

============================================================
14. PROMPT 5 — REPORTNI KO‘R-KO‘RONA COMPLETE DEB QABUL QILMA
============================================================

PROMPT 5 completion report Learning Intelligence qismini yaxshi
bajargan bo‘lishi mumkin.

Lekin reviewerlar keyin aniqlagan CRITICAL/HIGH masalalar alohida
tekshirilsin.

Har bir quyidagi finding uchun:

CODE EVIDENCE
+
TEST EVIDENCE

kerak.

============================================================
15. CRITICAL — MASTERY LOCK BYPASS
============================================================

Reviewer finding:

"urinishi bor mavzu ochiq"

qoidasi next-topic lockni bypass qilishi mumkin.

Math/Physics:

attempt mavjud
≠
topic mastered
≠
next topic unlocked.

Next sequential topic faqat canonical mastery rule bilan ochilsin.

79% → LOCKED.
80% → ELIGIBLE.

Historyga bu lockni qo‘llama.

============================================================
16. COUNTABLE ATTEMPT — 2/2 TRAP
============================================================

Reviewer finding:

dynamic plan hajmi kichrayib:

2/2

bo‘lsa accidental mastery attempt bo‘lib qolishi mumkin.

Canonical "countable attempt" definition yarat/reuse qil.

Attempt validity faqat:

answered == generated_plan_size

bilan belgilanmasin.

Terminal reason + intended assessment semantics + valid lifecycle
hisobga olinsin.

Accidental 2-question plan mastery gate'ni bypass qilmasin.

============================================================
17. CANONICAL ATTEMPT LIFECYCLE
============================================================

Attempt/session states aniq bo‘lsin.

Conceptual:

ACTIVE
COMPLETED
EARLY_STOP
ABORTED
EXPIRED
INVALIDATED

Exact enum architecturega mos.

Terminal paths:
BIRTA canonical finalize service orqali.

============================================================
18. 5-ERROR EARLY STOP
============================================================

Known reviewer finding:

5 ta xatoda majburiy stop `_finish`ga yetmay qolishi mumkin.

Fix:

5-error stop ham canonical terminal path.

Handler:

mastered=False

ni o‘zboshimchalik bilan yozmasin.

Canonical mastery/progress service qaror qilsin.

============================================================
19. FINALIZE IDEMPOTENCY
============================================================

Same attempt ikki marta finalize bo‘lsa:

consecutive_fails
faqat bir marta.

Shuningdek:

mastery
quota
help eligibility
review schedule
analytics
attention

double mutate bo‘lmasin.

============================================================
20. /TEST FLOW
============================================================

Reviewer finding:

`/test` savolni bittadan beradi va plan/sessionga yozilmasa valid answer
STALE deb rad qilinishi mumkin.

Fix.

Assigned current question:
VALID.

Foreign/stale:
DENY.

============================================================
21. BIRGA FLOW
============================================================

Reviewer finding:

`birga` savoli jrn_test_ids selection pooldan olib tashlangach
answer validation uni stale deb ko‘rishi mumkin.

"used for future selection"
va
"currently assigned question"

ikki xil state.

Current assigned question answerable bo‘lib qolsin.

============================================================
22. DUPLICATE ANSWER
============================================================

Same question/same attempt:

second answer:
no duplicate state mutation.

Quota:
once.

Progress:
once.

Analytics:
reasonable dedup.

============================================================
23. MissingGreenlet
============================================================

Known reviewer finding:

IntegrityError
→ rollback
→ expired ORM object lazy access
→ MissingGreenlet.

Fix transaction lifecycle.

Rollbackdan oldin primitive values capture
yoki
rollbackdan keyin clean re-query.

Expected duplicate business condition handlerni yiqitmasin.

============================================================
24. WEBAPP 403 / 409
============================================================

Prompt 6 journey.js/ui.js bilan semantic integration qil.

403
409
stale session
network error
5xx

da:

spinner to‘xtasin.

UI qotmasin.

Useful recovery action bo‘lsin.

============================================================
25. EVENT DURABILITY
============================================================

PROMPT 5 event improvementsni integration branchga olib kel.

Existing:

user_events
user_sessions

reuse qil.

In-memory deque:
yagona source of truth emas.

PROMPT 5 spool implementationni inspect qil.

Ensure:

- idempotency;
- durable accepted events;
- recovery;
- no unreasonable duplicates;
- Mini App events;
- subject/user correctness.

============================================================
26. EVENT SPOOL SAFETY
============================================================

Known risk:

data/event_spool writable bo‘lmasa durability yo‘qoladi.

Local startup/preflightda spool path writabilityni tekshir.

Failure:
silent bo‘lmasin.

Log/health indication bo‘lsin.

Productionga tegma.

============================================================
27. ACTIVITY SEMANTICS
============================================================

last_active_at
va
last_learning_at

ma’nosi aniq bo‘lsin.

Meaningful learning:

answer
test
theory
video learning action
review
mistake practice
Mini App learning.

Settings ochish:
learning emas.

============================================================
28. SESSION TRACKING
============================================================

Session:

user
subject
start
last meaningful activity
end/duration.

Abandoned session:
infinite duration emas.

============================================================
29. REPETITION — FINAL PRODUCT DECISION
============================================================

Canonical schedule:

3 → 7 → 30 → 90.

Alohida parallel +3 engine yaratma.

Existing takror.py/takror_sanasi architecture saqlansin.

============================================================
30. OLD REPETITION DATA MIGRATION
============================================================

Eski semantics:

1 = 7
2 = 30
3 = 90

Yangi semantics:

1 = 3
2 = 7
3 = 30
4 = 90

Existing historical rows uchun semantic preservation migration
tayyorla:

old 1 → new 2
old 2 → new 3
old 3 → new 4

LEKIN:

PRODUCTIONDA RUN QILMA.

Faqat local/staging DB COPY ustida test qil.

Migration:
idempotent
auditable
backup-first
rollback-aware.

============================================================
31. REVIEW FAILURE
============================================================

Review <80:

weak signal.

May:
- add mistake signal;
- theory/video recommendation;
- expert analytics.

Do NOT:
automatically destroy historical mastery.
Do NOT:
block current progression automatically.

============================================================
32. 10-MASTERED-TOPIC REVIEW
============================================================

Math/Physics:

10 MASTERED topics
→ larger review.

Not:
10 opened.
Not:
10 attempted.

Historyga bu sequential rule majburan qo‘llanmasin.

============================================================
33. XATO DAFTARI
============================================================

Historical wrong answers preserved.

Later correct:
history delete qilinmasin.

Student can repractice by subject.

Quota:
canonical quota service.

============================================================
34. RESPONSE TIME
============================================================

time_seconds:
analytics only.

Slow response:
not automatic punishment.
not automatic mastery penalty.

============================================================
35. REMINDERS
============================================================

Active today:
NO inactivity reminder.

Adaptive usual learning time:
if enough data.

Maximum:
3 inactivity reminders per episode.

Then:
attention signal.

No infinite reminders.

============================================================
36. NOTIFICATION DEDUP
============================================================

Audit:

notifier.py
premium_eslatma.py
kunlik_norma.py
PROMPT 5 eslatma engine
PROMPT 6 Continue notification changes.

One user:
multiple overlapping spam notifications olmasin.

============================================================
37. ATTENTION ENGINE
============================================================

Reasons may include:

HELP_REQUEST
3_VALID_ATTEMPTS_BELOW_80
INACTIVITY
HISTORY_TARGET_MISS
WEAK_REVIEW
REVIEW_BACKLOG

Same student:
one operational object with reasons if architecture supports.

============================================================
38. HISTORY — FINAL PRODUCT RULE
============================================================

History:

NO Math/Physics 80% sequential lock.

Free navigation:
class → topic.

Premium daily target:

100 ANSWERED QUESTIONS.

99:
INCOMPLETE.

100:
COMPLETE.

120:
COMPLETE.

============================================================
39. EXPERT 3-DAY REPORT
============================================================

Subject isolated.

Math expert:
Math only.

Physics:
Physics only.

History:
History only.

Report:

- active students;
- attention cases;
- repeated valid <80;
- open help;
- inactivity;
- review backlog;
- History target misses.

LOCAL generation only.

Real expertga yuborma.

============================================================
40. RESUME / CONTINUE
============================================================

PROMPT 5 service
va
PROMPT 6 UI

BIRTA canonical Continue logicdan foydalansin.

Priority:

1. unfinished valid session;
2. recent not-mastered topic;
3. due review;
4. recent topic;
5. next appropriate topic;
6. subject home.

Bot va Mini App bir xil qaror ko‘rsatsin.

============================================================
41. PROMPT 6 — UXNI SEMANTIC PORT QIL
============================================================

PROMPT 6 ni oddiy branch merge qilma.

PROMPT 2/5 bilan conflict bo‘lgan fayllarni qo‘lda semantic merge qil.

PROMPT 6 dan saqlansin:

- simplified bot menu;
- returning-user Continue;
- subject persistence;
- answered keyboard state;
- AI explanation context;
- theory album;
- Mini App 2.0;
- design system;
- bottom navigation;
- subject-specific homes;
- topic/test/theory screens;
- mistakes;
- repetition;
- results;
- premium UI;
- responsive/dark mode;
- visual QA improvements.

============================================================
42. BOT ROLE
============================================================

Bot:

- onboarding;
- notification;
- reminder;
- quick actions;
- Continue;
- concise results;
- expert help;
- Mini App gateway.

Mini App:
primary learning workspace.

============================================================
43. BOT MAIN MENU
============================================================

Target concise menu:

▶️ Davom etish
📚 O‘rganish
📊 Natijalar
🌐 Mini App
⚙️ Menyu

Existing backward-compatible button handlers saqlansin where needed.

============================================================
44. THEORY TELEGRAM EXPERIENCE
============================================================

User requirement:

Nazariya plain PDF tanloviga aylanmasin.

All relevant theory pages:
textbook order.

Telegram native album/media-group.

Max platform batchga mos:
10 + next batch.

No manual:
1-qism / 2-qism selection.

No forced visual:
1/5, 2/5.

End CTA:

Test
Video if exists
Back to topic.

============================================================
45. THEORY CONTENT SAFETY
============================================================

Scientific contentni rewrite qilma.

No AI invented theory.
No invented formulas.
No invented diagrams.

Missing source:
safe fallback/log.

============================================================
46. AI "TUSHUNTIRIB BERING"
============================================================

AI receives server-side trusted context:

subject
topic
question
options
student answer
correct answer
existing explanation

Callback textga trust qilma.

No irrelevant automatic praise.

============================================================
47. ANSWER BUTTON UX
============================================================

Answer accepted:

old A/B/C/D active qolmasin.

Duplicate click:
safe "already answered".

No second mutation.

============================================================
48. MINI APP DESIGN SYSTEM
============================================================

PROMPT 6 design system saqlansin.

Brand direction:

primary:
#2A2E7A

gold:
#D99B1F
sparingly.

Flat
clean
premium
mobile-first.

No unnecessary redesign if current PROMPT 6 implementation already meets this.

============================================================
49. MINI APP NAVIGATION
============================================================

Bottom navigation target:

Bosh sahifa
O‘rganish
Takrorlash
Natijalar

Subject switch:
header/context control.

============================================================
50. MATH / PHYSICS HOME
============================================================

Show:

Continue
current topic
mastery/progress
80% rule
theory/video/test
review/mistakes.

============================================================
51. HISTORY HOME
============================================================

Show prominently:

TODAY:
X / 100.

Class → topic.

No 80% lock language.

============================================================
52. FREE USER — FINAL PRODUCT DECISION
============================================================

THIS IS NOW FIXED:

ALL SUBJECTS:

FREE = 20 ANSWERED QUESTIONS PER DAY.

NOT 10.

Update canonical configuration/service.

Do NOT scatter literal `20` throughout handlers.

One canonical quota policy.

============================================================
53. WHAT CONSUMES FREE QUOTA
============================================================

Accepted ANSWER consumes quota.

Does not consume:

page open
menu
theory view
video view
subject switch.

Repractice/mistake/review question:
if actual accepted answer under free policy,
canonical quota applies.

============================================================
54. FREE QUOTA BYPASS TEST
============================================================

Check:

journey
/test
/oqish
birga
mistakes
review
Mini App
legacy routes.

No route keeps old 10.
No route bypasses 20.
No double consumption.

============================================================
55. FREE LIMIT UX
============================================================

At 20:

first show useful result:

answered
correct
accuracy/progress

then:

"Bugungi bepul savollaringiz yakunlandi."

Soft CTA:
Premium / contact.

No aggressive selling.

============================================================
56. PREMIUM USER
============================================================

Premium subject:
not constrained by free 20.

Other non-premium subject:
still free policy.

Subject-specific.

============================================================
57. FIX KNOWN oquv_api BUG
============================================================

PROMPT 6 report identified:

webapp/oquv_api.py

get_db_user(session, auth)

argument/order issue.

Inspect actual signature and caller.

Fix correctly.

Add regression test.

Do not leave known auth/API bug for release.

============================================================
58. DEV_AUTH_BYPASS
============================================================

PROMPT 2 left DEV_AUTH_BYPASS as known debt.

Audit it.

Requirement:

Production-default path cannot accidentally enable dev bypass.

If needed:
fail-safe config guard.

Do not remove legitimate local development capability if tests depend on it.

But production-like config:
bypass OFF.

============================================================
59. PLACEMENT SUBJECT ISOLATION
============================================================

Known Prompt 2 open point:
placement state may be cross-subject.

Audit.

Math diagnostic must not overwrite Physics/other subject diagnostic state.

If fixing requires schema:
make additive local migration.

No production run.

============================================================
60. record_attempt CONCURRENCY
============================================================

Known Prompt 1/2 issue:

daily count Python `+=` race between Bot/Mini App.

Now that free quota = 20:
this becomes important.

Fix canonical quota consumption atomically enough for SQLite.

Concurrent accepted answers must not allow >20 free answers because of lost updates.

Add concurrency regression test.

============================================================
61. MOCK RAM STATE
============================================================

Prompt 2 left mock RAM-state issue.

Do not unnecessarily redesign whole mock engine.

But ensure:
subject/auth/quota/security regressions absent.

If mock state restart loss remains:
document clearly unless straightforward safe fix exists.

============================================================
62. ai_chats SUBJECT CONTEXT
============================================================

Known fansiz ai_chats issue.

At minimum ensure:
AI explanation/current learning context does not cross subjects.

Schema migration only if necessary.

Do not over-expand into unrelated chat product rewrite.

============================================================
63. DB INIT / MIGRATION — CRITICAL
============================================================

Prompt 1 found:

init_db:
many ALTER statements
inside unsafe broad try.

Reviewer also found:
init_db can recreate rollback-removed schema.

This MUST be addressed before release candidate.

============================================================
64. SEPARATE RESPONSIBILITIES
============================================================

INIT
≠
MIGRATION
≠
ROLLBACK.

Application startup should not silently perform uncontrolled migration.

Do not create a massive new framework unless necessary.

But migration state must be deterministic and visible.

============================================================
65. DDL SAFETY
============================================================

Before destructive/reversible LOCAL schema operation:

backup.

Migration failures:
visible.

Do not swallow critical ALTER error and continue as if successful.

============================================================
66. MIGRATION VERSIONING
============================================================

Inspect current migrations.

If no canonical migration version mechanism exists:
introduce the minimum robust mechanism needed for Prompt 5 + Admin 2.0 changes.

Must support:

- applied state;
- idempotent check;
- explicit run;
- rollback awareness where provided.

Avoid overengineering.

============================================================
67. ADMIN 2.0 — IMPLEMENT ONLY AFTER P2/P5/P6 INTEGRATED
============================================================

Now inspect Admin 2.0 v2 plan/reviews.

Do not blindly implement old reviewed version.

Use latest reviewed/decomposed plan.

Admin 2.0 must depend on PROMPT 2 canonical authorization.

============================================================
68. ADMIN ROLES
============================================================

Target:

STUDENT
HEAD_ADMIN
EXPERT
VIDEO_ADMIN
SALES_ADMIN

Do not create a third role authority system.

Use canonical Prompt 2 permissions.

============================================================
69. ONE ADMIN ENTRY
============================================================

One canonical admin entry/panel.

Legacy routes may bridge safely.

Do not abruptly delete working legacy route unless tests prove safe.

Buttons primary UX.

No dependence on hidden slash commands for normal admin work.

============================================================
70. HEAD ADMIN
============================================================

Sections:

Students
Subjects
Analytics
Staff
Sales/subscriptions
Videos
Help
Excel
Settings

First screen:
key metrics only.

Drill down:
subject/student.

============================================================
71. STAFF MANAGEMENT
============================================================

Head admin:

Telegram ID
→ role
→ subject(s)
→ confirmation.

Revoke:
authorization disappears immediately.

Reviewer finding:
last role removed must NOT leave residual permissions.

Canonical huquq loader must filter active role + active permission.

============================================================
72. EXPERT
============================================================

Expert:
assigned subjects only.

Can:

- own-subject analytics;
- student attention;
- help requests;
- inspect content;
- propose content correction.

Cannot:
cross-subject access.

============================================================
73. EXPERT CONTENT CORRECTION
============================================================

Expert changes:
NOT immediate live.

Workflow:

DRAFT/PENDING
→ Head Admin
→ APPROVED / REJECTED.

Audit:

old value
proposed value
actor
subject
timestamp
decision.

============================================================
74. STUDENT HELP
============================================================

Math/Physics:

same valid topic
3 valid completed attempts
each <80

→ offer Expert Help.

"Valid" uses canonical attempt definition.

2/2 accidental attempts do NOT trigger this.

Open duplicate request:
do not create another.

Relevant subject expert notified via local/mock in tests.

Expert:
"Yordam berildi"
→ resolved.

============================================================
75. VIDEO ADMIN
============================================================

Assigned subject only.

Subject
→ topic
→ upload.

Video:
immediate live.

No head-admin approval needed.

Archive integration:
configurable/mock locally.

No real Telegram archive in this task.

============================================================
76. VIDEO VERSIONING
============================================================

Reviewer finding must stay fixed:

slot semantics:

topic-part video:
its own slot.

Each method/example video:
its own slot.

New version must not hide unrelated example videos.

Replace/deactivate:
old version history preserved.

============================================================
77. SALES ADMIN
============================================================

Assigned subject only.

Store:

first name
last name
phone
Telegram ID
subject
amount
sale date
start
end
created_by.

============================================================
78. SUBSCRIPTION
============================================================

Default:
55 days.

Central configurable constant/policy.

Can:
extend arbitrary days
revoke
close.

Statuses:

ACTIVE
EXPIRED
REVOKED

Canonical premium_huquqi reads this correctly.

============================================================
79. SUBSCRIPTION AUDIT
============================================================

Reviewer finding:

system expiry event must be representable without fake admin.

subscription_events:

actor_id nullable for SYSTEM action.

Audit:

CREATE
EXTEND
REVOKE
EXPIRE.

============================================================
80. ADMIN BACKFILL / ROLLBACK
============================================================

Reviewer finding:

migration backfill IDs must be traceable for rollback.

If Admin 2.0 migration creates compatibility/backfill rows:
store inserted IDs/marker in migration/app_settings mechanism.

Rollback must know exactly what it owns.

============================================================
81. MULTI-SUBJECT STAFF COMPATIBILITY
============================================================

Reviewer finding:

legacy `role_subject_id` compatibility must not accidentally give
multi-subject employee access to every subject.

Legacy functions should consume canonical permission cache/resolution.

No NULL = ALL implicit authorization unless explicitly HEAD_ADMIN.

============================================================
82. SALES EXPIRY NOTIFICATION
============================================================

Foundation for:

student
+
relevant sales admin

expiry notification.

LOCAL/mock only.

No real message.

============================================================
83. EXCEL
============================================================

Head admin:
export analytics/sales/student data.

Subject-specific exports.

Expert:
only authorized subject export if policy allows.

No cross-subject leakage.

============================================================
84. AUDIT LOG
============================================================

Sensitive admin actions audit:

staff grant/revoke
content approve/reject
video upload/replace/deactivate
subscription create/extend/revoke
help resolve.

============================================================
85. ADMIN ATTENTION PANEL
============================================================

Use Prompt 5 attention engine.

Do NOT build separate attention truth.

Expert sees:
own subject.

Head admin:
all subjects with filter.

============================================================
86. FEATURE FLAGS
============================================================

All new risky background automation stays OFF by default unless current architecture explicitly requires otherwise.

Especially:

real reminders
real 3-day reports
archive sends.

LOCAL test can explicitly enable with mocks.

Production config untouched.

============================================================
87. TEST STRATEGY — BASELINE FIRST
============================================================

Before semantic merge:
record baseline per worktree.

After each major integration stage:
run focused tests.

Do not wait until 200 changed files to test.

============================================================
88. REQUIRED TEST GROUP A — AUTH
============================================================

Test:

student admin deny
head admin allow
expert own subject allow
expert foreign subject deny
video admin own subject
video foreign deny
sales own subject
sales foreign deny
revoked last role = no access
forged callback subject deny
direct API foreign subject deny.

============================================================
89. REQUIRED TEST GROUP B — PREMIUM
============================================================

Math premium → Math allow.
Math premium → Physics free.
Physics premium → Physics allow.
Expired → deny.
Revoked → deny.
Multiple subject subscriptions → each independently correct.

============================================================
90. REQUIRED TEST GROUP C — FREE 20
============================================================

For ALL subjects:

19 accepted → available.
20th accepted → accepted and reaches limit.
21st → denied for free.

Across multiple sessions:
still 20 total/day according to chosen canonical scope.

Subject switch cannot bypass.

Bot + Mini App concurrent requests cannot bypass.

Duplicate answer does not consume twice.

============================================================
91. REQUIRED TEST GROUP D — MASTERY
============================================================

Math:
79 fail.
80 pass.

Physics:
79 fail.
80 pass.

Attempt existence:
no unlock.

Accidental 2/2:
no false mastery.

History:
no 80 sequential lock.

============================================================
92. REQUIRED TEST GROUP E — ATTEMPT
============================================================

Normal completion.
5-error early stop.
Double finalize.
Duplicate answer.
Stale answer.
Foreign question.
Wrong attempt.
Wrong subject.
`/test`.
`birga`.
journey.
Mini App.

============================================================
93. REQUIRED TEST GROUP F — TRANSACTION
============================================================

IntegrityError duplicate
→ rollback
→ no MissingGreenlet
→ DB session still usable.

============================================================
94. REQUIRED TEST GROUP G — REPETITION
============================================================

Mastered:
+3.

Then:
+7.
+30.
+90.

Failure:
weak signal,
no forced progression block.

10 mastered:
large review.

9:
no review.

Duplicate:
none.

============================================================
95. REQUIRED TEST GROUP H — MISTAKES
============================================================

Wrong:
appears.

Later correct:
history preserved.

Subject isolated.

Free quota:
canonical.

============================================================
96. REQUIRED TEST GROUP I — REMINDERS
============================================================

Studied today:
no inactivity reminder.

Inactive:
eligible.

Returns after first:
next suppressed.

Max:
3.

Fourth:
none.

Then:
attention.

Dedup:
works.

============================================================
97. REQUIRED TEST GROUP J — EXPERT REPORT
============================================================

Math:
only Math.

Physics:
only Physics.

History:
only History.

Repeated valid <80:
included.

Invalid attempt:
not included.

Open help:
included.

Inactivity:
included.

History 99:
included.

History 100:
not target-miss.

============================================================
98. REQUIRED TEST GROUP K — CONTINUE
============================================================

Priority:

unfinished session
recent failed topic
due review
recent topic
next topic
home.

Deleted/stale resource:
safe fallback.

Bot and Mini App:
same decision.

============================================================
99. REQUIRED TEST GROUP L — MINI APP
============================================================

403:
recover.

409:
recover.

5xx:
recover.

network:
recover.

No infinite spinner.

Foreign subject:
deny.

Premium:
correct.

Inactive subject:
deny.

============================================================
100. REQUIRED TEST GROUP M — ADMIN
============================================================

Cover latest Admin 2.0 plan’s test matrix.

At minimum:

staff grant/revoke
subject permissions
expert content proposal
head approval/reject
help request/resolve
video upload/version
sales subscription
expiry event
system actor NULL
rollback/backfill
Excel subject isolation.

============================================================
101. REQUIRED TEST GROUP N — DB
============================================================

Fresh DB init.
Existing DB.
Migration once.
Migration second run.
Rollback if supported.
Post-rollback normal startup.
No silent recreation of intentionally rolled-back migration state.
quick_check.
foreign_key_check delta.

============================================================
102. VISUAL QA
============================================================

After semantic integration rerun Prompt 6 visual QA.

At minimum:

Math Home
Physics Home
History Home
Topic
Theory
Test
Pass result
Fail result
Review
Mistakes
Premium
Results/Profile
Admin main
Expert attention
Video admin
Sales admin

Viewports:

320
390
430
768
1280

Light/dark where supported.

============================================================
103. TELEGRAM BOT QA
============================================================

Mock/local Telegram objects only.

Check:

new user
returning user
free
Math Premium
Physics Premium
History Premium
multiple subscription
failed topic
mastered
review due
20 quota reached
help request
expert
video admin
sales admin
head admin.

============================================================
104. THEORY QA
============================================================

1 page
2 pages
10 pages
15 pages
missing page
duplicate page
long filename
diagram
formula
multiple subjects.

Order deterministic.

No cross-subject theory.

============================================================
105. PERFORMANCE
============================================================

Inspect:

event write
quota consume
attention query
expert report
admin dashboard
review lookup.

Avoid obvious:
N+1
full-table per user
unbounded memory queue.

SQLite constraints respected.

============================================================
106. SECURITY
============================================================

Explicitly test:

forged subject
forged user
forged question
forged attempt
stale callback
duplicate callback
premium cross-subject
staff cross-subject
Mini App auth
HMAC ticket replay
ticket expiry
wrong-user ticket
wrong-question ticket.

============================================================
107. DO NOT "FIX" TESTS BY WEAKENING THEM
============================================================

If existing test fails because requirement changed:
document why before changing test.

Never delete assertion merely to get green.

If baseline failure exists:
prove baseline comparison.

============================================================
108. CONTENT TEST FAILURES
============================================================

Known local environment may lack data/content trees.

Separate:

CODE FAILURE

from:

MISSING LOCAL CONTENT / ENVIRONMENT FAILURE.

Do not claim full PASS if suite could not actually run.

Report exact counts.

============================================================
109. NO INVENTED CONTENT
============================================================

Do not create:

fake questions
fake history questions
fake theory
fake videos
fake answers
fake analytics
fake student data.

Tests:
fixtures/mocks allowed.

============================================================
110. GIT HYGIENE
============================================================

Create logical LOCAL commits after stable stages.

Suggested:

1. integration/prompt2-security
2. integration/prompt5-learning-core
3. integration/prompt5-critical-fixes
4. integration/prompt6-ux
5. integration/admin2
6. integration/final-qa-fixes

Exact commit names flexible.

DO NOT PUSH.

============================================================
111. DO NOT DELETE SOURCE WORKTREES
============================================================

Prompt 2/5/6 original worktrees remain recovery sources.

Do not remove them.

Do not garbage collect them.

============================================================
112. DEFINITION OF DONE
============================================================

LOCAL RELEASE CANDIDATE is READY only if:

[ ] Prompt 2 canonical auth integrated.
[ ] Staff subject isolation works.
[ ] Premium subject isolation works.
[ ] HMAC question security preserved.
[ ] Mastery lock bypass closed.
[ ] 2/2 trap closed.
[ ] Countable attempt defined.
[ ] 5-error early stop canonical.
[ ] Finalize idempotent.
[ ] MissingGreenlet regression closed.
[ ] `/test` valid answers work.
[ ] `birga` valid answers work.
[ ] WebApp 403/409 recovery works.
[ ] Event durability works.
[ ] last_learning semantics work.
[ ] 3→7→30→90 works.
[ ] historical repetition migration prepared/tested.
[ ] 10-topic review works.
[ ] mistakes works.
[ ] active student gets no inactivity reminder.
[ ] max 3 reminders.
[ ] attention engine works.
[ ] expert 3-day report isolated.
[ ] Continue shared by Bot/Mini App.
[ ] Prompt 6 UX semantically integrated.
[ ] Telegram theory albums work.
[ ] Free quota = 20 everywhere.
[ ] No old 10/day path remains.
[ ] Concurrent quota bypass closed.
[ ] oquv_api get_db_user bug fixed.
[ ] init/migration/rollback lifecycle safe.
[ ] Admin 2.0 uses canonical Prompt 2 auth.
[ ] Last-role revoke removes permissions.
[ ] Video slot/version semantics correct.
[ ] Sales subscription subject-specific.
[ ] SYSTEM expiry audit supports actor_id NULL.
[ ] Backfill rollback traceable.
[ ] Multi-subject staff compatibility safe.
[ ] Full local regression completed.
[ ] Security suite completed.
[ ] Visual QA rerun.
[ ] Production touched = NO.

============================================================
113. COMPLETION REPORT
============================================================

At the end produce:

# UZZEHN — MASTER INTEGRATION COMPLETION REPORT

## 1. Executive Summary

What was integrated.
What was fixed.
Whether local RC is ready.

## 2. Production Safety

Production touched:
SSH:
Deploy:
Production DB:
Production env:
Real Telegram messages:
Push:

Expected all:
NO

## 3. Starting State

Common base:
Prompt 2 branch/HEAD/status:
Prompt 5 branch/HEAD/status:
Prompt 6 branch/HEAD/status:
Admin plan version:

## 4. Recovery

Checkpoint:
DB backup:
quick_check:
integrity_check:
foreign_key_check:

## 5. Integration Branch

Branch:
Worktree:
HEAD:

## 6. Prompt 2 Integration

Authorization:
Permissions:
Subject isolation:
Premium:
HMAC:
State safety:

## 7. Prompt 5 Learning Intelligence

Events:
Sessions:
Activity:
Repetition:
10-topic review:
Mistakes:
Reminder:
Attention:
Expert report:
Resume:

## 8. Reviewer Critical Findings

For EACH:

FINDING:
ROOT CAUSE:
FIX:
FILES:
TEST:
STATUS:

Mandatory findings:

- mastery lock bypass
- 2/2 trap
- countable attempt
- /test stale
- birga stale
- 5-error stop
- finalize idempotency
- consecutive_fails duplication
- MissingGreenlet
- init_db rollback
- DDL backup
- WebApp 403/409

## 9. Free Quota

Old:
New:
Canonical service:
Flows audited:
Concurrency:
20 boundary tests:

## 10. Repetition Migration

Old semantics:
New semantics:
Backfill:
Local test:
Rollback:
Production run:
NO

## 11. Prompt 6 Integration

Bot UX:
Continue:
Theory:
AI explanation:
Mini App:
Design system:
Math:
Physics:
History:
Responsive:
Dark mode:

## 12. Known API Fixes

oquv_api:
DEV_AUTH_BYPASS:
placement:
ai_chats:
mock state:

## 13. Admin 2.0

Head admin:
Expert:
Video admin:
Sales admin:
Help:
Content approval:
Subscription:
Excel:
Audit:

## 14. Database

Tables added:
Columns:
Indexes:
Migration versions:
init_db changes:
Rollback behavior:

## 15. Semantic Merge Conflicts

For each important conflict:

FILE:
PROMPT 2 requirement:
PROMPT 5 requirement:
PROMPT 6/Admin requirement:
FINAL RESOLUTION:

Especially:

journey.py
jurnal.py
notifier
repetition
Mini App API
journey.js/ui.js
database/init
roles/admin

## 16. Tests

GROUP | PASSED | FAILED | ERROR | SKIPPED

Auth
Premium
Quota
Mastery
Attempt
Transaction
Repetition
Mistakes
Reminder
Expert
Continue
Mini App
Admin
DB
Security
Regression

## 17. Baseline Comparison

BASELINE:
...

FINAL:
...

NEW FAILURES:
...

## 18. Visual QA

SCREEN | VIEWPORT | THEME | RESULT

## 19. Bot QA

FLOW | RESULT

## 20. Security QA

CASE | RESULT

## 21. Performance / Concurrency

Event writes:
Quota:
SQLite:
Attention:
Reports:
Admin:

## 22. Files Changed

FILE:
SOURCE SPRINT:
CHANGE:
WHY:
RISK:

## 23. Git Commits

List local integration commits.

## 24. Remaining Risks

CRITICAL:
HIGH:
MEDIUM:
LOW:

## 25. Remaining Technical Debt

Clearly distinguish:
release blocker
vs
later improvement.

## 26. Intentionally Deferred

Anything not done and why.

## 27. Release Blockers

If any.

## 28. LOCAL RELEASE CANDIDATE STATUS

READY / NOT READY

Do not say READY if any critical requirement above lacks test evidence.

## 29. Production Migration Plan

PLAN ONLY.

Do not execute.

Include:
backup
migration order
feature flags
smoke tests
rollback checkpoints.

## 30. Recommended Next Step

Only recommendation.

Do not execute deployment.

============================================================
114. FINAL STOP
============================================================

After the completion report:

STOP.

DO NOT:

- deploy;
- connect to production;
- push;
- run production migrations;
- enable production flags;
- send real reminders;
- send real expert reports;
- send archive videos;
- message real students/admins.

Wait for explicit authorization.