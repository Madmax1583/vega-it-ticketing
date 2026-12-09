CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL, description TEXT, assigned_by TEXT, assigned_to TEXT,
    priority TEXT DEFAULT 'Medium', status TEXT DEFAULT 'Open', progress INTEGER DEFAULT 0,
    due_date TEXT, vendor_flag INTEGER DEFAULT 0, vendor_status TEXT, vendor_remark TEXT,
    reminder_date TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS task_comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL, comment TEXT NOT NULL, commented_by TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL, message TEXT NOT NULL, is_read INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS vendor_followups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL, vendor_name TEXT, followup_status TEXT DEFAULT 'Pending from Vendor',
    vendor_remark TEXT, due_date TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chat_threads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL, created_by TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id INTEGER NOT NULL, sender TEXT NOT NULL, message TEXT NOT NULL,
    linked_ticket_id INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS user_status (
    username TEXT PRIMARY KEY, display_name TEXT, status TEXT DEFAULT 'Available',
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS asset_registry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id TEXT, asset_type TEXT, location TEXT, vendor TEXT, purchase_date TEXT, warranty_end TEXT,
    status TEXT DEFAULT 'Active', hostname TEXT, serial_no TEXT, user_name TEXT, purchase_value REAL,
    make_model TEXT, notes TEXT, domain_name TEXT, windows_edition TEXT, windows_key TEXT,
    office_edition TEXT, office_key TEXT, o365_status TEXT, warranty_text TEXT, asset_source TEXT, entity TEXT
);
CREATE TABLE IF NOT EXISTS repair_vendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, contact_person TEXT, phone TEXT, email TEXT, address TEXT, is_active INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS asset_repairs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER, hostname TEXT, repair_date TEXT NOT NULL, problem_description TEXT, diagnosis TEXT,
    repair_type TEXT, vendor_id INTEGER, cost_amount REAL DEFAULT 0, currency TEXT DEFAULT 'INR',
    warranty_claimed INTEGER DEFAULT 0, warranty_details TEXT, status TEXT DEFAULT 'completed',
    related_ticket_id INTEGER, remarks TEXT, created_by TEXT, created_at TEXT DEFAULT (datetime('now')), entity TEXT
);
CREATE TABLE IF NOT EXISTS it_expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT NOT NULL, category TEXT NOT NULL, description TEXT, amount REAL NOT NULL DEFAULT 0,
    currency TEXT DEFAULT 'INR', related_asset_id INTEGER, related_repair_id INTEGER, vendor_id INTEGER,
    payment_mode TEXT, bill_number TEXT, bill_attached INTEGER DEFAULT 0, created_by TEXT,
    created_at TEXT DEFAULT (datetime('now')), entity TEXT
);
CREATE TABLE IF NOT EXISTS pmp_assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hostname TEXT, asset_type TEXT, make_model TEXT, location TEXT, in_pm_scope INTEGER DEFAULT 0,
    check_frequency TEXT, age_text TEXT, source TEXT DEFAULT 'pmp_excel', entity TEXT, UNIQUE(hostname)
);
CREATE TABLE IF NOT EXISTS pmp_checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pmp_asset_id INTEGER, hostname TEXT, period_label TEXT, due_date TEXT, done_date TEXT,
    status TEXT, remarks TEXT, updated_by TEXT, updated_at TEXT DEFAULT (datetime('now')), entity TEXT
);
INSERT OR IGNORE INTO user_status (username, display_name, status) VALUES
 ('amit','Amit','Available'),('satish','Satish','Available'),('ranjan','Ranjan','Available'),
 ('priyanshu','Priyanshu','Available'),('manish','Manish','Available'),('satender','Mr. Satender Vashisht','Available');
