-- Vega Ticketing local SQLite / Cloudflare D1 schema
-- This schema matches the fields used by script.py.

PRAGMA foreign_keys = ON;

-- Existing application users
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    displayname TEXT NOT NULL,
    role TEXT NOT NULL,
    passwordhash TEXT,
    active INTEGER DEFAULT 1,
    mustchangepassword INTEGER DEFAULT 1,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    updatedat TEXT DEFAULT CURRENT_TIMESTAMP
);

-- IT tickets
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    username TEXT,
    department TEXT,
    complaint TEXT,
    location TEXT,
    attendedby TEXT,
    status TEXT DEFAULT 'Open',
    category TEXT DEFAULT 'Other',
    starttime TEXT,
    closetime TEXT,
    resolutiontime INTEGER DEFAULT 0,
    remarks TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    updatedat TEXT DEFAULT CURRENT_TIMESTAMP
);

-- NAS backup logs
CREATE TABLE IF NOT EXISTS nas_backups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    servername TEXT,
    status TEXT DEFAULT 'Success',
    storageused REAL DEFAULT 0,
    remarks TEXT,
    method TEXT,
    duration TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Existing task tables retained for local operation
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    assignedby TEXT,
    assignedto TEXT,
    priority TEXT DEFAULT 'Medium',
    status TEXT DEFAULT 'Open',
    progress INTEGER DEFAULT 0,
    duedate TEXT,
    vendorflag INTEGER DEFAULT 0,
    vendorstatus TEXT,
    vendorremark TEXT,
    reminderdate TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    updatedat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS taskcomments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    taskid INTEGER NOT NULL,
    comment TEXT NOT NULL,
    commentedby TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (taskid) REFERENCES tasks(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    message TEXT NOT NULL,
    isread INTEGER DEFAULT 0,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS vendorfollowups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticketid INTEGER NOT NULL,
    vendorname TEXT,
    followupstatus TEXT DEFAULT 'Pending from Vendor',
    vendorremark TEXT,
    duedate TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ticketid) REFERENCES tickets(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS chatthreads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    createdby TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chatmessages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    threadid INTEGER NOT NULL,
    sender TEXT NOT NULL,
    message TEXT NOT NULL,
    linkedticketid INTEGER,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (threadid) REFERENCES chatthreads(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS userstatus (
    username TEXT PRIMARY KEY,
    displayname TEXT,
    status TEXT DEFAULT 'Available',
    updatedat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS assetregistry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assetid TEXT,
    assettype TEXT,
    location TEXT,
    vendor TEXT,
    purchasedate TEXT,
    warrantyend TEXT,
    status TEXT DEFAULT 'Active',
    hostname TEXT,
    serialno TEXT,
    username TEXT,
    purchasevalue REAL,
    makemodel TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS repairvendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contactperson TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    isactive INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS assetrepairs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assetid INTEGER,
    hostname TEXT,
    repairdate TEXT NOT NULL,
    problemdescription TEXT,
    diagnosis TEXT,
    repairtype TEXT,
    vendorid INTEGER,
    costamount REAL DEFAULT 0,
    currency TEXT DEFAULT 'INR',
    warrantyclaimed INTEGER DEFAULT 0,
    warrantydetails TEXT,
    status TEXT DEFAULT 'completed',
    relatedticketid INTEGER,
    remarks TEXT,
    createdby TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS itexpenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expensedate TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    amount REAL NOT NULL DEFAULT 0,
    currency TEXT DEFAULT 'INR',
    relatedassetid INTEGER,
    relatedrepairid INTEGER,
    vendorid INTEGER,
    paymentmode TEXT,
    billnumber TEXT,
    billattached INTEGER DEFAULT 0,
    createdby TEXT,
    createdat TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pmpassets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hostname TEXT,
    assettype TEXT,
    makemodel TEXT,
    location TEXT,
    inpmscope INTEGER DEFAULT 0,
    checkfrequency TEXT,
    agetext TEXT,
    source TEXT DEFAULT 'pmpexcel',
    entity TEXT,
    UNIQUE(hostname)
);

CREATE TABLE IF NOT EXISTS pmpchecks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pmpassetid INTEGER,
    hostname TEXT,
    periodlabel TEXT,
    duedate TEXT,
    donedate TEXT,
    status TEXT,
    remarks TEXT,
    updatedby TEXT,
    updatedat TEXT DEFAULT CURRENT_TIMESTAMP,
    entity TEXT
);

-- Indexes for common filters and reporting
CREATE INDEX IF NOT EXISTS idx_tickets_date ON tickets(date);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_tickets_location ON tickets(location);
CREATE INDEX IF NOT EXISTS idx_tickets_attendedby ON tickets(attendedby);
CREATE INDEX IF NOT EXISTS idx_tickets_category ON tickets(category);
CREATE INDEX IF NOT EXISTS idx_nas_date ON nas_backups(date);
CREATE INDEX IF NOT EXISTS idx_nas_servername ON nas_backups(servername);
CREATE INDEX IF NOT EXISTS idx_nas_status ON nas_backups(status);
CREATE INDEX IF NOT EXISTS idx_taskcomments_taskid ON taskcomments(taskid);
CREATE INDEX IF NOT EXISTS idx_vendorfollowups_ticketid ON vendorfollowups(ticketid);
CREATE INDEX IF NOT EXISTS idx_chatmessages_threadid ON chatmessages(threadid);