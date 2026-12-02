CREATE TABLE IF NOT EXISTS households (
    ration_card TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    mobile      TEXT,
    ward        TEXT,
    points      REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS deposits (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ration_card TEXT NOT NULL,
    category    TEXT NOT NULL,
    grams       REAL NOT NULL,
    reward      REAL NOT NULL,
    status      TEXT NOT NULL,       -- ACCEPTED / REJECTED
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ration_card) REFERENCES households(ration_card)
);