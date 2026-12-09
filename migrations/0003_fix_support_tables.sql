DROP TABLE IF EXISTS tasks;
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL, description TEXT, assigned_by TEXT, assigned_to TEXT,
    priority TEXT DEFAULT 'Medium', status TEXT DEFAULT 'Open', progress INTEGER DEFAULT 0,
    due_date TEXT, vendor_flag INTEGER DEFAULT 0, vendor_status TEXT, vendor_remark TEXT,
    reminder_date TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
DROP TABLE IF EXISTS notifications;
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL, message TEXT NOT NULL, is_read INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
DROP TABLE IF EXISTS assetregistry;
DROP TABLE IF EXISTS assetrepairs;
DROP TABLE IF EXISTS chatmessages;
DROP TABLE IF EXISTS chatthreads;
DROP TABLE IF EXISTS itexpenses;
DROP TABLE IF EXISTS pmpassets;
DROP TABLE IF EXISTS pmpchecks;
DROP TABLE IF EXISTS repairvendors;
DROP TABLE IF EXISTS taskcomments;
DROP TABLE IF EXISTS userstatus;
DROP TABLE IF EXISTS vendorfollowups;
