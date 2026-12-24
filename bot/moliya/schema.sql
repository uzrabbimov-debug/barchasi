-- UZZEHN Moliya · sxema v1
-- Barcha summalar butun son: tiyin (1 so‘m = 100 tiyin). FLOAT ishlatilmaydi.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);

-- Hisoblar rejasi (chart of accounts)
CREATE TABLE IF NOT EXISTS accounts (
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  type TEXT NOT NULL CHECK (type IN ('asset','liability','equity','revenue','expense')),
  is_system INTEGER NOT NULL DEFAULT 0,
  active INTEGER NOT NULL DEFAULT 1
);

-- Kassalar (har biri o‘z hisobiga bog‘langan)
CREATE TABLE IF NOT EXISTS cash_accounts (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  kind TEXT NOT NULL DEFAULT 'bank' CHECK (kind IN ('bank','naqd','hamkor','boshqa')),
  purpose TEXT,
  account_id INTEGER NOT NULL UNIQUE REFERENCES accounts(id),
  opening_balance INTEGER NOT NULL DEFAULT 0,
  bank_balance INTEGER,
  reconciled_at TEXT,
  active INTEGER NOT NULL DEFAULT 1
);

-- Kontragentlar: hamkorlar, investorlar, xodimlar, boshqa shaxslar
CREATE TABLE IF NOT EXISTS partners (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  role TEXT NOT NULL DEFAULT 'hamkor' CHECK (role IN ('hamkor','investor','xodim','ustoz','boshqa')),
  tg_id INTEGER,
  account_id INTEGER NOT NULL UNIQUE REFERENCES accounts(id),
  active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS expense_categories (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  parent_id INTEGER REFERENCES expense_categories(id),
  group_code TEXT,           -- reklama | ai_it | oylik | boshqa
  active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS subjects (
  id INTEGER PRIMARY KEY,     -- ai_ustoz.db subjects.id bilan bir xil
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS periods (
  month TEXT PRIMARY KEY,     -- 'YYYY-MM'
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','closed')),
  closed_by INTEGER, closed_at TEXT
);

-- Jurnal yozuvlari
CREATE TABLE IF NOT EXISTS journal_entries (
  id INTEGER PRIMARY KEY,
  entry_date TEXT NOT NULL,                    -- 'YYYY-MM-DD'
  kind TEXT NOT NULL,                          -- kirim, chiqim, otkazma, qarz_berish, ...
  memo TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','posted','void')),
  idempotency_key TEXT UNIQUE,
  source TEXT,                                 -- bot_sotuv, qolda, bank, telegram, meta, tizim
  source_ref TEXT,
  reverses_id INTEGER REFERENCES journal_entries(id),
  reversed_by_id INTEGER REFERENCES journal_entries(id),
  subject_id INTEGER, partner_id INTEGER REFERENCES partners(id),
  receipt_id INTEGER, bank_txn_id INTEGER,
  created_by INTEGER, created_at TEXT NOT NULL,
  approved_by INTEGER, approved_at TEXT,
  version INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS ix_je_date ON journal_entries(entry_date, status);

CREATE TABLE IF NOT EXISTS journal_lines (
  id INTEGER PRIMARY KEY,
  entry_id INTEGER NOT NULL REFERENCES journal_entries(id) ON DELETE CASCADE,
  account_id INTEGER NOT NULL REFERENCES accounts(id),
  debit INTEGER NOT NULL DEFAULT 0 CHECK (debit >= 0),
  credit INTEGER NOT NULL DEFAULT 0 CHECK (credit >= 0),
  subject_id INTEGER, partner_id INTEGER REFERENCES partners(id),
  cash_account_id INTEGER REFERENCES cash_accounts(id),
  category_id INTEGER REFERENCES expense_categories(id),
  product TEXT, note TEXT,
  CHECK ((debit = 0) <> (credit = 0))
);
CREATE INDEX IF NOT EXISTS ix_jl_acc ON journal_lines(account_id);

-- Sotuv yozuvlari (kirimlar moduli uchun batafsil maydonlar)
CREATE TABLE IF NOT EXISTS revenue_records (
  id INTEGER PRIMARY KEY,
  entry_id INTEGER NOT NULL UNIQUE REFERENCES journal_entries(id),
  sold_at TEXT NOT NULL, subject_id INTEGER, product_type TEXT, product_name TEXT,
  unit_price INTEGER NOT NULL, qty INTEGER NOT NULL DEFAULT 1, discount INTEGER NOT NULL DEFAULT 0,
  total INTEGER NOT NULL, customer_name TEXT, phone TEXT, tg_id INTEGER,
  payment_type TEXT, cash_account_id INTEGER REFERENCES cash_accounts(id), received_by TEXT,
  receipt_file TEXT, course_start TEXT, course_end TEXT, payment_status TEXT, sub_status TEXT,
  source_key TEXT UNIQUE, note TEXT,
  CHECK (total = unit_price * qty - discount)
);

CREATE TABLE IF NOT EXISTS expense_records (
  id INTEGER PRIMARY KEY,
  entry_id INTEGER NOT NULL UNIQUE REFERENCES journal_entries(id),
  title TEXT NOT NULL, purpose TEXT, category_id INTEGER REFERENCES expense_categories(id),
  subcategory TEXT, subject_id INTEGER, product TEXT, qty INTEGER DEFAULT 1,
  spent_at TEXT NOT NULL, from_whom TEXT, to_whom TEXT, for_whom TEXT,
  paid_by_partner_id INTEGER REFERENCES partners(id), cash_account_id INTEGER REFERENCES cash_accounts(id),
  payment_type TEXT, amount INTEGER NOT NULL, orig_currency TEXT, orig_amount INTEGER, bank_fee INTEGER DEFAULT 0,
  receipt_file TEXT, tg_link TEXT, bank_txn_ref TEXT, note TEXT
);

-- Qarzlar va oldi-berdi
CREATE TABLE IF NOT EXISTS loans (
  id INTEGER PRIMARY KEY,
  direction TEXT NOT NULL CHECK (direction IN ('berilgan','olingan')),
  partner_id INTEGER NOT NULL REFERENCES partners(id),
  principal INTEGER NOT NULL CHECK (principal > 0),
  purpose TEXT, issued_at TEXT NOT NULL, due_at TEXT,
  kind TEXT NOT NULL DEFAULT 'qarz' CHECK (kind IN ('qarz','avans')),
  entry_id INTEGER NOT NULL REFERENCES journal_entries(id),
  note TEXT
);
CREATE TABLE IF NOT EXISTS loan_repayments (
  id INTEGER PRIMARY KEY,
  loan_id INTEGER NOT NULL REFERENCES loans(id),
  amount INTEGER NOT NULL CHECK (amount > 0),
  paid_at TEXT NOT NULL,
  entry_id INTEGER NOT NULL REFERENCES journal_entries(id)
);

CREATE TABLE IF NOT EXISTS investments (
  id INTEGER PRIMARY KEY,
  partner_id INTEGER NOT NULL REFERENCES partners(id),
  invested_at TEXT NOT NULL, amount INTEGER NOT NULL CHECK (amount > 0),
  currency TEXT NOT NULL DEFAULT 'UZS', orig_amount INTEGER,
  cash_account_id INTEGER NOT NULL REFERENCES cash_accounts(id),
  purpose TEXT, subject_id INTEGER, project TEXT,
  kind TEXT NOT NULL CHECK (kind IN ('kapital','qarz')),
  returned INTEGER NOT NULL DEFAULT 0,
  receipt_file TEXT, agreement_file TEXT, note TEXT,
  entry_id INTEGER NOT NULL REFERENCES journal_entries(id)
);

-- Foyda taqsimoti qoidalari va hisob-kitoblari
CREATE TABLE IF NOT EXISTS profit_rules (
  id INTEGER PRIMARY KEY,
  subject_id INTEGER,                         -- NULL = umumiy
  partner_id INTEGER NOT NULL REFERENCES partners(id),
  percent_bp INTEGER NOT NULL CHECK (percent_bp BETWEEN 0 AND 10000),   -- foizning yuzdan biri: 2550 = 25.50%
  valid_from TEXT NOT NULL, valid_to TEXT,
  status TEXT NOT NULL DEFAULT 'tasdiqlanmagan' CHECK (status IN ('tasdiqlanmagan','tasdiqlangan')),
  source TEXT, approved_by INTEGER, approved_at TEXT
);
CREATE TABLE IF NOT EXISTS profit_distributions (
  id INTEGER PRIMARY KEY,
  month TEXT NOT NULL, subject_id INTEGER,
  revenue INTEGER NOT NULL, expenses INTEGER NOT NULL, taxes INTEGER NOT NULL DEFAULT 0,
  net_profit INTEGER NOT NULL, distributable INTEGER NOT NULL, retained INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'hisoblangan' CHECK (status IN ('hisoblangan','tasdiqlangan','bekor')),
  entry_id INTEGER REFERENCES journal_entries(id),
  created_at TEXT NOT NULL, approved_by INTEGER, approved_at TEXT,
  UNIQUE (month, subject_id, status)
);
CREATE TABLE IF NOT EXISTS profit_shares (
  id INTEGER PRIMARY KEY,
  distribution_id INTEGER NOT NULL REFERENCES profit_distributions(id),
  partner_id INTEGER NOT NULL REFERENCES partners(id),
  percent_bp INTEGER NOT NULL, amount INTEGER NOT NULL, paid INTEGER NOT NULL DEFAULT 0
);

-- Foyda to‘lovi qaysi ulushga tegishli: bekor qilinganda ulush qoldig‘i tiklanadi
CREATE TABLE IF NOT EXISTS profit_payments (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id),
  share_id INTEGER NOT NULL REFERENCES profit_shares(id), amount INTEGER NOT NULL
);

-- Bank importi
CREATE TABLE IF NOT EXISTS bank_imports (
  id INTEGER PRIMARY KEY, bank TEXT NOT NULL, filename TEXT, file_sha256 TEXT NOT NULL UNIQUE,
  rows_total INTEGER, rows_new INTEGER, rows_dup INTEGER, uploaded_by INTEGER, uploaded_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bank_transactions (
  id INTEGER PRIMARY KEY,
  import_id INTEGER REFERENCES bank_imports(id),
  bank TEXT NOT NULL, cash_account_id INTEGER REFERENCES cash_accounts(id),
  txn_date TEXT NOT NULL, amount INTEGER NOT NULL,           -- + kirim, - chiqim
  counterparty TEXT, description TEXT, raw TEXT,
  fingerprint TEXT NOT NULL UNIQUE,
  suggested_kind TEXT, suggested_category_id INTEGER,
  status TEXT NOT NULL DEFAULT 'kutilmoqda' CHECK (status IN ('kutilmoqda','moslandi','kiritildi','etiborsiz')),
  entry_id INTEGER REFERENCES journal_entries(id), receipt_id INTEGER
);

-- Telegram cheklari
CREATE TABLE IF NOT EXISTS receipts (
  id INTEGER PRIMARY KEY,
  chat_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
  sender_tg INTEGER, sender_name TEXT, file_id TEXT, caption TEXT, reply_text TEXT,
  amount INTEGER, paid_at TEXT, payer_partner_id INTEGER REFERENCES partners(id), for_whom TEXT,
  purpose TEXT, subject_id INTEGER, category_id INTEGER, bank TEXT, card_last4 TEXT, txn_ref TEXT,
  status TEXT NOT NULL DEFAULT 'loyiha' CHECK (status IN ('loyiha','moslandi','tasdiqlandi','rad')),
  bank_txn_id INTEGER REFERENCES bank_transactions(id), entry_id INTEGER REFERENCES journal_entries(id),
  mismatch TEXT, created_at TEXT NOT NULL,
  UNIQUE (chat_id, message_id)
);

-- Meta reklama statistikasi (faqat o‘qish; buxgalteriyaga emas, billing bank orqali kiradi)
CREATE TABLE IF NOT EXISTS marketing_spend (
  id INTEGER PRIMARY KEY, platform TEXT NOT NULL DEFAULT 'meta',
  day TEXT NOT NULL, campaign TEXT, adset TEXT, ad TEXT, subject_id INTEGER, product TEXT,
  spend_minor INTEGER NOT NULL, currency TEXT NOT NULL DEFAULT 'USD',
  impressions INTEGER, clicks INTEGER, leads INTEGER, sales INTEGER,
  UNIQUE (platform, day, campaign, adset, ad)
);

-- Rollar va audit
CREATE TABLE IF NOT EXISTS fin_roles (
  tg_id INTEGER PRIMARY KEY,
  role TEXT NOT NULL CHECK (role IN ('super','buxgalter','admin','hamkor','ustoz','koruvchi')),
  partner_id INTEGER REFERENCES partners(id),
  subjects TEXT              -- vergul bilan ajratilgan subject_id lar, NULL = hammasi
);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY, at TEXT NOT NULL, actor INTEGER, action TEXT NOT NULL,
  entity TEXT, entity_id INTEGER, details TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);

-- Tasdiqlangan yozuvni o‘chirib/o‘zgartirib bo‘lmaydi
CREATE TRIGGER IF NOT EXISTS trg_no_delete_posted BEFORE DELETE ON journal_entries
WHEN OLD.status = 'posted' BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_yozuvni_ochirib_bolmaydi'); END;
CREATE TRIGGER IF NOT EXISTS trg_no_edit_posted_lines BEFORE UPDATE ON journal_lines
WHEN (SELECT status FROM journal_entries WHERE id = OLD.entry_id) = 'posted'
BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_qatorni_ozgartirib_bolmaydi'); END;
CREATE TRIGGER IF NOT EXISTS trg_no_delete_posted_lines BEFORE DELETE ON journal_lines
WHEN (SELECT status FROM journal_entries WHERE id = OLD.entry_id) = 'posted'
BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_qatorni_ochirib_bolmaydi'); END;
CREATE TRIGGER IF NOT EXISTS trg_no_insert_posted_lines BEFORE INSERT ON journal_lines
WHEN (SELECT status FROM journal_entries WHERE id = NEW.entry_id) = 'posted'
BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_yozuvga_qator_qoshib_bolmaydi'); END;
-- Posting: debet = kredit va kamida 2 qator bo‘lishi shart
CREATE TRIGGER IF NOT EXISTS trg_balanced_on_post BEFORE UPDATE OF status ON journal_entries
WHEN NEW.status = 'posted' AND OLD.status <> 'posted' AND (
  (SELECT COALESCE(SUM(debit),0) - COALESCE(SUM(credit),0) FROM journal_lines WHERE entry_id = NEW.id) <> 0
  OR (SELECT COUNT(*) FROM journal_lines WHERE entry_id = NEW.id) < 2)
BEGIN SELECT RAISE(ABORT, 'debet_kredit_teng_emas'); END;
-- Yopilgan oyga yozib bo‘lmaydi
CREATE TRIGGER IF NOT EXISTS trg_closed_period BEFORE UPDATE OF status ON journal_entries
WHEN NEW.status = 'posted' AND OLD.status <> 'posted'
 AND (SELECT status FROM periods WHERE month = substr(NEW.entry_date,1,7)) = 'closed'
BEGIN SELECT RAISE(ABORT, 'oy_yopilgan'); END;
-- Tasdiqlangan yozuvdan keyin faqat bekor qilish havolasi va audit maydonlari o‘zgaradi
CREATE TRIGGER IF NOT EXISTS trg_posted_immutable BEFORE UPDATE ON journal_entries
WHEN OLD.status = 'posted' AND (NEW.status <> 'posted' OR NEW.entry_date <> OLD.entry_date OR NEW.kind <> OLD.kind)
BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_yozuv_ozgarmaydi'); END;

CREATE TABLE IF NOT EXISTS fin_jobs (
  name TEXT PRIMARY KEY, last_run TEXT NOT NULL, ok INTEGER NOT NULL, result TEXT, error TEXT
);
CREATE TABLE IF NOT EXISTS fin_confirmations (
  id INTEGER PRIMARY KEY, source_key TEXT NOT NULL UNIQUE, kind TEXT NOT NULL,
  details TEXT NOT NULL, resolution TEXT, resolved_by INTEGER, resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS fin_coverage (
  source TEXT PRIMARY KEY, first_date TEXT, last_date TEXT, rows INTEGER NOT NULL, months TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS profit_rule_history (
  id INTEGER PRIMARY KEY, rule_id INTEGER NOT NULL REFERENCES profit_rules(id),
  action TEXT NOT NULL, percent_bp INTEGER NOT NULL, at TEXT NOT NULL, actor INTEGER
);
CREATE TABLE IF NOT EXISTS pair_movements (
  id INTEGER PRIMARY KEY, from_partner_id INTEGER NOT NULL REFERENCES partners(id),
  to_partner_id INTEGER NOT NULL REFERENCES partners(id),
  entry_date TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount >= 0),
  purpose TEXT, receipt_file TEXT, note TEXT, kind TEXT NOT NULL,
  CHECK(from_partner_id <> to_partner_id)
);
CREATE TABLE IF NOT EXISTS investment_returns (
  id INTEGER PRIMARY KEY, investment_id INTEGER NOT NULL REFERENCES investments(id),
  entry_id INTEGER NOT NULL UNIQUE REFERENCES journal_entries(id), amount INTEGER NOT NULL CHECK(amount > 0)
);


CREATE TRIGGER IF NOT EXISTS trg_posted_metadata_immutable BEFORE UPDATE ON journal_entries
WHEN OLD.status='posted' AND (
  NEW.memo IS NOT OLD.memo OR NEW.idempotency_key IS NOT OLD.idempotency_key
  OR NEW.source IS NOT OLD.source OR NEW.source_ref IS NOT OLD.source_ref
  OR NEW.subject_id IS NOT OLD.subject_id OR NEW.partner_id IS NOT OLD.partner_id
  OR NEW.approved_by IS NOT OLD.approved_by OR NEW.approved_at IS NOT OLD.approved_at
)
BEGIN SELECT RAISE(ABORT, 'tasdiqlangan_yozuv_ozgarmaydi'); END;

CREATE TABLE IF NOT EXISTS fin_rules (
  name TEXT PRIMARY KEY, match TEXT NOT NULL, action TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 1, created_by INTEGER
);
CREATE TABLE IF NOT EXISTS fin_rule_runs (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL REFERENCES fin_rules(name),
  bank_ids TEXT NOT NULL, entry_ids TEXT NOT NULL, undone_at TEXT
);
CREATE TABLE IF NOT EXISTS fin_product_prices (
  amount INTEGER NOT NULL, product TEXT NOT NULL, subject_id INTEGER,
  UNIQUE(amount, product, subject_id)
);
CREATE TABLE IF NOT EXISTS fin_revenue_subjects (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id), subject_id INTEGER NOT NULL
);

-- Tarixiy reyestr va import partiyalari (tarix.py)
CREATE TABLE IF NOT EXISTS tarix_reyestr (
  id INTEGER PRIMARY KEY, kalit TEXT NOT NULL UNIQUE, partiya TEXT,
  sana TEXT, xabar_sanasi TEXT, summa INTEGER NOT NULL, valyuta TEXT DEFAULT 'UZS', asl_summa INTEGER,
  kimdan TEXT, kimga TEXT, tolovchi TEXT, kim_uchun TEXT, kassadan INTEGER, kassaga INTEGER, fan_id INTEGER, mahsulot TEXT,
  tur TEXT NOT NULL, kategoriya TEXT, maqsad TEXT, tolov_turi TEXT,
  chek_id INTEGER, bank_ids TEXT, tg_link TEXT, excel TEXT, dalillar TEXT,
  daraja TEXT NOT NULL CHECK (daraja IN ('A','B','C','D','E')),
  holat TEXT NOT NULL DEFAULT 'ochiq' CHECK (holat IN ('kiritilgan','ochiq','takror','biznesga_oid_emas','javob_berildi')),
  entry_id INTEGER, izoh TEXT, savol TEXT, sabab TEXT, guruh TEXT, taklif TEXT,
  hamkor_id INTEGER, javob TEXT, javob_bergan INTEGER, javob_vaqti TEXT,
  javob_yozuvlari TEXT, asl TEXT      -- javob ochgan yozuvlar va savolning javobdan oldingi holati (qaytarish uchun)
);
CREATE INDEX IF NOT EXISTS ix_tarix_holat ON tarix_reyestr(holat, guruh);
CREATE TABLE IF NOT EXISTS tarix_partiya (
  id TEXT PRIMARY KEY, boshlandi TEXT NOT NULL, tugadi TEXT, qaytarildi TEXT, amallar TEXT NOT NULL DEFAULT '[]',
  oldin TEXT, keyin TEXT
);

-- Bitta reklama to‘lovi bir necha fanga tegishli bo‘lsa: aniq ulushlar (subject_id NULL = haqiqatan barcha fanlar uchun)
CREATE TABLE IF NOT EXISTS fin_xarajat_ulush (
  id INTEGER PRIMARY KEY, entry_id INTEGER NOT NULL REFERENCES journal_entries(id),
  subject_id INTEGER, amount INTEGER NOT NULL CHECK (amount > 0)
);
CREATE INDEX IF NOT EXISTS ix_xarajat_ulush ON fin_xarajat_ulush(entry_id);
-- Reklama to‘lovining dalili: qaysi akkaunt, qaysi kvitansiya, qaysi kampaniyalar
CREATE TABLE IF NOT EXISTS reklama_dalil (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id), akkaunt TEXT NOT NULL, sana TEXT, usd REAL, ref TEXT, kampaniya TEXT
);
-- Kreditor hisobiga yozilgan foiz va komissiya, hamda to‘lovning qismlari
CREATE TABLE IF NOT EXISTS kredit_yozuv (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id), partner_id INTEGER NOT NULL REFERENCES partners(id),
  tur TEXT NOT NULL CHECK (tur IN ('foiz','komissiya','tolov')), asosiy INTEGER NOT NULL DEFAULT 0,
  foiz INTEGER NOT NULL DEFAULT 0, komissiya INTEGER NOT NULL DEFAULT 0, izoh TEXT, receipt_file TEXT
);

-- Bir marta yuborilgan amal ikkinchi marta yozilmasin (tarmoq uzilib qayta yuborilsa)
CREATE TABLE IF NOT EXISTS fin_amal (kalit TEXT PRIMARY KEY, javob TEXT NOT NULL, vaqt TEXT NOT NULL);

-- ───────── Mahsulotlar va narxlar (narx.py) ─────────
CREATE TABLE IF NOT EXISTS narx_mahsulot (
  id INTEGER PRIMARY KEY, kod TEXT NOT NULL UNIQUE, nomi TEXT NOT NULL,
  tur TEXT NOT NULL CHECK (tur IN ('kurs_oy','kurs_toliq','premium','el_qollanma','bosma_qollanma','mock','toplam')),
  fan_id INTEGER REFERENCES subjects(id), kalit TEXT NOT NULL, muddat_kun INTEGER, tavsif TEXT,
  holat TEXT NOT NULL DEFAULT 'faol' CHECK (holat IN ('faol','arxiv','narxsiz')), yaratildi TEXT NOT NULL,
  elon_eski INTEGER                                -- e’londa ustidan chizib ko‘rsatiladigan narx (masalan, 599 000), hisob-kitobga kirmaydi
);
CREATE TABLE IF NOT EXISTS narx_versiya (
  id INTEGER PRIMARY KEY, mahsulot_id INTEGER NOT NULL REFERENCES narx_mahsulot(id), narx INTEGER NOT NULL CHECK (narx>=0),
  amal_dan TEXT NOT NULL, manba TEXT NOT NULL, taklif_id INTEGER, yaratildi TEXT NOT NULL, kim INTEGER
);
CREATE INDEX IF NOT EXISTS ix_narx_versiya ON narx_versiya(mahsulot_id, amal_dan);
CREATE TRIGGER IF NOT EXISTS narx_versiya_ozgarmas BEFORE UPDATE ON narx_versiya BEGIN SELECT RAISE(ABORT,'narx_tarixi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS narx_versiya_ochirilmas BEFORE DELETE ON narx_versiya BEGIN SELECT RAISE(ABORT,'narx_tarixi_ozgarmaydi'); END;
CREATE TABLE IF NOT EXISTS narx_taklif (
  id INTEGER PRIMARY KEY, mahsulotlar TEXT NOT NULL, eski TEXT NOT NULL, yangi INTEGER NOT NULL CHECK (yangi>0), amal_dan TEXT NOT NULL, sabab TEXT NOT NULL,
  kim INTEGER, yaratildi TEXT NOT NULL, holat TEXT NOT NULL DEFAULT 'kutilmoqda' CHECK (holat IN ('kutilmoqda','tasdiqlandi','rad')),
  qaror_kim INTEGER, qaror_vaqti TEXT, qaror_izoh TEXT,
  yangilar TEXT,                                   -- {mahsulot_id: narx}: guruhda har biriga alohida narx bo‘lsa (foizli o‘zgartirish, qaytarish)
  qaytargan INTEGER                                -- qaysi taklifni bekor qilib, oldingi narxni tiklagan
);
-- Aksiya (hammaga ko‘rinadigan chegirma) va tarif (faqat sharti to‘g‘ri kelgan o‘quvchiga) bitta jadvalda: hisoblash qoidasi ham bitta
CREATE TABLE IF NOT EXISTS narx_aksiya (
  id INTEGER PRIMARY KEY, kod TEXT UNIQUE, nomi TEXT NOT NULL, tur TEXT NOT NULL CHECK (tur IN ('foiz','summa','narx')), qiymat INTEGER NOT NULL CHECK (qiymat>0),
  kalitlar TEXT NOT NULL, fan_id INTEGER, boshi TEXT, oxiri TEXT, holat TEXT NOT NULL DEFAULT 'kutilmoqda' CHECK (holat IN ('kutilmoqda','tasdiqlandi','rad','toxtatildi')),
  manba TEXT, izoh TEXT, tarixiy INTEGER NOT NULL DEFAULT 0, kim INTEGER, yaratildi TEXT NOT NULL, qaror_kim INTEGER, qaror_vaqti TEXT,
  kimga TEXT NOT NULL DEFAULT 'hamma' CHECK (kimga IN ('hamma','birinchi_oy','keyingi_oy','yangi','eski','individual')),
  promo TEXT, mijoz TEXT, ustuvorlik INTEGER NOT NULL DEFAULT 0, limit_soni INTEGER
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_narx_promo ON narx_aksiya(promo) WHERE promo IS NOT NULL AND holat IN ('kutilmoqda','tasdiqlandi');
CREATE TABLE IF NOT EXISTS narx_kuzatuv (
  id INTEGER PRIMARY KEY, kalit TEXT NOT NULL, fan_id INTEGER, platforma TEXT NOT NULL, joy TEXT NOT NULL, narx INTEGER, eski_narx INTEGER,
  sana TEXT, havola TEXT, faol INTEGER NOT NULL DEFAULT 1, jonli INTEGER NOT NULL DEFAULT 0, izoh TEXT, korildi TEXT NOT NULL,
  UNIQUE(platforma, joy, kalit, fan_id)
);
CREATE TABLE IF NOT EXISTS narx_uzatish (
  id INTEGER PRIMARY KEY, taklif_id INTEGER, aksiya_id INTEGER, tizim TEXT NOT NULL, holat TEXT NOT NULL CHECK (holat IN ('uzatildi','xato','qolda','bajarildi','eskirdi')),
  natija TEXT, urinish INTEGER NOT NULL DEFAULT 1, vaqt TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS narx_sotuv (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id), mahsulot_id INTEGER, kalit TEXT NOT NULL, fan_id INTEGER, soni INTEGER NOT NULL DEFAULT 1,
  versiya_id INTEGER, katalog_narx INTEGER, aksiya_id INTEGER, manba TEXT NOT NULL
);
-- Sotilgan narx o‘zgarmaydi: tuzatish faqat teskari yozuv va yangi yozuv bilan
CREATE TRIGGER IF NOT EXISTS sotuv_narxi_ozgarmas BEFORE UPDATE OF unit_price, qty, discount, total, sold_at ON revenue_records
WHEN NEW.unit_price<>OLD.unit_price OR NEW.qty<>OLD.qty OR NEW.discount<>OLD.discount OR NEW.total<>OLD.total OR NEW.sold_at<>OLD.sold_at
BEGIN SELECT RAISE(ABORT,'sotuv_narxi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS sotuv_ochirilmas BEFORE DELETE ON revenue_records BEGIN SELECT RAISE(ABORT,'sotuv_narxi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS narx_sotuv_ozgarmas BEFORE UPDATE ON narx_sotuv BEGIN SELECT RAISE(ABORT,'sotuv_narxi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS narx_sotuv_ochirilmas BEFORE DELETE ON narx_sotuv BEGIN SELECT RAISE(ABORT,'sotuv_narxi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS narx_taklif_ozgarmas BEFORE UPDATE OF mahsulotlar, eski, yangi, yangilar, amal_dan ON narx_taklif BEGIN SELECT RAISE(ABORT,'narx_tarixi_ozgarmaydi'); END;
CREATE TRIGGER IF NOT EXISTS narx_aksiya_ozgarmas BEFORE UPDATE OF tur, qiymat, kalitlar, fan_id, boshi, oxiri, kimga, promo, mijoz, ustuvorlik, limit_soni ON narx_aksiya BEGIN SELECT RAISE(ABORT,'narx_tarixi_ozgarmaydi'); END;
-- Sotuv qaysi dalil bilan mahsulotga bog‘langani; dalili yetmaganlari savol bo‘lib turadi
CREATE TABLE IF NOT EXISTS narx_dalil (
  entry_id INTEGER PRIMARY KEY REFERENCES journal_entries(id), holat TEXT NOT NULL CHECK (holat IN ('boglandi','savol','javob')), daraja TEXT,
  mijoz TEXT, telefon TEXT, qisman INTEGER NOT NULL DEFAULT 0, dalillar TEXT, savol TEXT, kim INTEGER, vaqt TEXT NOT NULL
);
-- Kanallardagi narx yozilgan postlar: qaysi mahsulot, qaysi narx, tahrir qilsa bo‘ladimi
CREATE TABLE IF NOT EXISTS narx_kanal (
  username TEXT PRIMARY KEY, nomi TEXT NOT NULL, fan_id INTEGER, tahrir INTEGER, qadalgan INTEGER, oxirgi TEXT, xato TEXT
);
CREATE TABLE IF NOT EXISTS narx_post (
  id INTEGER PRIMARY KEY, kanal TEXT NOT NULL REFERENCES narx_kanal(username), xabar INTEGER NOT NULL, sana TEXT NOT NULL, matn TEXT NOT NULL, html TEXT, media TEXT,
  tugmalar TEXT, emoji INTEGER NOT NULL DEFAULT 0, holat TEXT NOT NULL CHECK (holat IN ('faol','tarixiy','tugagan','ochirilgan')), qolda INTEGER NOT NULL DEFAULT 0, korildi TEXT NOT NULL,
  UNIQUE(kanal, xabar)
);
CREATE TABLE IF NOT EXISTS narx_post_narx (
  post_id INTEGER NOT NULL REFERENCES narx_post(id), tartib INTEGER NOT NULL, kalit TEXT NOT NULL, fan_id INTEGER, narx INTEGER NOT NULL, eski INTEGER, qator TEXT, PRIMARY KEY(post_id, tartib)
);
CREATE TABLE IF NOT EXISTS narx_post_tahrir (
  id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES narx_post(id), eski TEXT NOT NULL, yangi TEXT NOT NULL, farq TEXT NOT NULL,
  usul TEXT NOT NULL CHECK (usul IN ('bot','qolda')), sabab TEXT, holat TEXT NOT NULL CHECK (holat IN ('taklif','tasdiqlandi','bajarildi','xato','eskirdi')),
  kim INTEGER, vaqt TEXT NOT NULL, natija TEXT, urinish INTEGER NOT NULL DEFAULT 0
);
-- Bannerlar katalogdan chiziladi; tasdiqlangani amalda turadi, eskisi saqlanadi
CREATE TABLE IF NOT EXISTS narx_banner (
  id INTEGER PRIMARY KEY, kalit TEXT NOT NULL, fan_id INTEGER, narx INTEGER NOT NULL, eski_narx INTEGER, aksiya_id INTEGER, tavsif TEXT NOT NULL, fayl TEXT,
  holat TEXT NOT NULL CHECK (holat IN ('kutilmoqda','amalda','eski','rad')), yaratildi TEXT NOT NULL, kim INTEGER, qaror_vaqti TEXT
);
