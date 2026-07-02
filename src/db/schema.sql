-- src/db/schema.sql
-- Database schema for the AI Incident Manager (Phase 6)

-- ── USERS ─────────────────────────────────────────────────────────────
CREATE TABLE users (
    id           SERIAL       PRIMARY KEY,          -- auto 1,2,3...
    email        VARCHAR(255) NOT NULL UNIQUE,       -- no two users share an email
    hashed_pw    VARCHAR(255) NOT NULL,              -- never store plain passwords (Phase 8)
    role         VARCHAR(20)  NOT NULL DEFAULT 'viewer',
    created_at   TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- ── INCIDENTS ─────────────────────────────────────────────────────────
CREATE TABLE incidents (
    id           SERIAL       PRIMARY KEY,
    user_id      INTEGER      NOT NULL REFERENCES users(id),   -- FOREIGN KEY
    service      VARCHAR(100) NOT NULL,
    severity     VARCHAR(20)  NOT NULL DEFAULT 'UNKNOWN',
    status       VARCHAR(20)  NOT NULL DEFAULT 'open',
    raw_log      TEXT,                                          -- the uploaded log
    analysis     JSONB,                                         -- flexible AI output
    created_at   TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- Index the columns we filter by most often (Phase 4 query params!)
CREATE INDEX idx_incidents_user_id  ON incidents(user_id);
CREATE INDEX idx_incidents_severity ON incidents(severity);

-- ── REPORTS ───────────────────────────────────────────────────────────
CREATE TABLE reports (
    id           SERIAL       PRIMARY KEY,
    incident_id  INTEGER      NOT NULL UNIQUE REFERENCES incidents(id),  -- 1:1
    summary      TEXT         NOT NULL,
    content      JSONB,
    created_at   TIMESTAMP    NOT NULL DEFAULT NOW()
);


-- Create a user
INSERT INTO users (email, hashed_pw) VALUES ('alice@x.com', '$2b$...hash...');

-- Create an incident belonging to user 1
INSERT INTO incidents (user_id, service, severity, status)
VALUES (1, 'payment-service', 'HIGH', 'open');

-- Read: all HIGH-severity incidents (uses the severity index)
SELECT * FROM incidents WHERE severity = 'HIGH';

-- Read with a JOIN: each incident plus its owner's email
SELECT incidents.id, incidents.service, users.email
FROM incidents
JOIN users ON incidents.user_id = users.id;
