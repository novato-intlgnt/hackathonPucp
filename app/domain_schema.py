"""Transactional SQLite schema evolution for the local domain."""

V2 = (
    """CREATE TABLE zones (
        id TEXT PRIMARY KEY NOT NULL,
        name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 120),
        geometry TEXT NOT NULL,
        source TEXT NOT NULL CHECK(source = 'manual'),
        version INTEGER NOT NULL CHECK(version > 0),
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL, archived_at TEXT
    ) STRICT""",
    """CREATE TABLE routes (
        id TEXT PRIMARY KEY NOT NULL,
        name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 120),
        geometry TEXT NOT NULL,
        source TEXT NOT NULL CHECK(source = 'manual'),
        zone_id TEXT REFERENCES zones(id),
        herd_id TEXT REFERENCES herds(id),
        version INTEGER NOT NULL CHECK(version > 0),
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL, archived_at TEXT
    ) STRICT""",
    """CREATE TABLE records (
        id TEXT PRIMARY KEY NOT NULL,
        herd_id TEXT NOT NULL REFERENCES herds(id),
        kind TEXT NOT NULL,
        observed_at TEXT NOT NULL,
        created_at TEXT NOT NULL,
        source TEXT NOT NULL CHECK(source = 'manual'),
        head_count INTEGER,
        text TEXT,
        CHECK ((kind = 'count' AND head_count IS NOT NULL
                AND head_count BETWEEN 0 AND 2147483647 AND text IS NULL)
            OR (kind = 'observation' AND head_count IS NULL
                AND text IS NOT NULL AND length(text) BETWEEN 1 AND 1000))
    ) STRICT""",
    "CREATE INDEX routes_zone ON routes(zone_id, id) WHERE archived_at IS NULL",
    "CREATE INDEX records_herd ON records(herd_id, id)",
    "CREATE INDEX records_latest_count ON records(herd_id, observed_at) WHERE kind = 'count'",
    """CREATE TABLE receipts (
        scope TEXT NOT NULL, id TEXT NOT NULL,
        request TEXT NOT NULL, response TEXT NOT NULL,
        PRIMARY KEY (scope, id)
    ) STRICT""",
)


def migrate_v2(db):
    for statement in V2:
        db.execute(statement)
    db.execute("PRAGMA user_version = 2")


def migrate_v3(db):
    db.execute("""CREATE TABLE plans (
        id TEXT PRIMARY KEY NOT NULL,
        herd_id TEXT NOT NULL REFERENCES herds(id),
        evaluated_at TEXT NOT NULL,
        request TEXT NOT NULL,
        inputs TEXT NOT NULL,
        result TEXT NOT NULL
    ) STRICT""")
    db.execute("PRAGMA user_version = 3")


def migrate_v4(db):
    db.execute("CREATE INDEX plans_herd_date ON plans(herd_id, evaluated_at DESC, id DESC)")
    db.execute("PRAGMA user_version = 4")


def migrate_v5(db):
    db.execute("""CREATE TABLE observed_receipts (
        id TEXT PRIMARY KEY NOT NULL, sha256 TEXT, confirmed_at TEXT, deleted_at TEXT,
        CHECK ((deleted_at IS NULL AND sha256 IS NOT NULL AND confirmed_at IS NOT NULL)
            OR (deleted_at IS NOT NULL AND sha256 IS NULL AND confirmed_at IS NULL))
    ) STRICT""")
    db.execute("""CREATE TABLE observed_sessions (
        id TEXT PRIMARY KEY NOT NULL REFERENCES observed_receipts(id),
        metadata TEXT NOT NULL, segment_count INTEGER NOT NULL, position_count INTEGER NOT NULL
    ) STRICT""")
    db.execute("""CREATE TABLE observed_segments (
        session_id TEXT NOT NULL REFERENCES observed_sessions(id) ON DELETE CASCADE,
        ordinal INTEGER NOT NULL, segment_id TEXT NOT NULL,
        PRIMARY KEY (session_id, ordinal), UNIQUE (session_id, segment_id)
    ) STRICT""")
    db.execute("""CREATE TABLE observed_positions (
        session_id TEXT NOT NULL, ordinal INTEGER NOT NULL, segment INTEGER NOT NULL,
        payload TEXT NOT NULL, PRIMARY KEY (session_id, ordinal),
        FOREIGN KEY (session_id, segment) REFERENCES observed_segments(session_id, ordinal) ON DELETE CASCADE
    ) STRICT""")
    db.execute("PRAGMA user_version = 5")
