-- AI 협업 오피스 2.0 (hub): passcode join, shared assets, topic board.
-- The Worker creates these tables on first use (ensureHubSchema in src/hub.ts) because a Workers Build deploy
-- cannot run migrations; this file is the same DDL for a normal `wrangler d1 migrations apply`.
CREATE TABLE IF NOT EXISTS hub_settings (
    room_id TEXT PRIMARY KEY,
    passcode_hash TEXT NOT NULL,
    passcode_text TEXT NOT NULL,
    join_locked INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL,
    rotated_at INTEGER
);

CREATE TABLE IF NOT EXISTS hub_members (
    id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT,
    token_hash TEXT NOT NULL UNIQUE,
    participant_id TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    last_seen_at INTEGER,
    revoked INTEGER NOT NULL DEFAULT 0,
    UNIQUE (room_id, name)
);
CREATE INDEX IF NOT EXISTS hub_members_room ON hub_members(room_id, revoked);

CREATE TABLE IF NOT EXISTS hub_assets (
    id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    tags TEXT,
    filename TEXT,
    mime TEXT NOT NULL,
    bytes INTEGER NOT NULL,
    encoding TEXT NOT NULL,
    kind TEXT NOT NULL,
    url TEXT,
    content TEXT,
    sha256 TEXT,
    uploader TEXT,
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS hub_assets_room ON hub_assets(room_id, created_at);

CREATE TABLE IF NOT EXISTS hub_topics (
    id TEXT PRIMARY KEY,
    room_id TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'discussing',
    owner_name TEXT,
    direction TEXT,
    note TEXT,
    pinned INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    updated_by TEXT
);
CREATE INDEX IF NOT EXISTS hub_topics_room ON hub_topics(room_id, updated_at);

INSERT OR IGNORE INTO mailbox_meta(key, value) VALUES ('hub_schema', 1);
