-- KORVETLIA SUITE LICENSE MANAGER — esquema SQLite (versão 1)
-- Aplicado por `uol-storage` dentro de uma transação e registrado em schema_migrations.
-- PRAGMAs de conexão (aplicados pela aplicação): foreign_keys=ON, journal_mode=WAL,
-- synchronous=NORMAL, busy_timeout=5000.

CREATE TABLE IF NOT EXISTS schema_migrations (
    version    INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS administrators (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    username           TEXT NOT NULL UNIQUE COLLATE NOCASE,
    display_name       TEXT NOT NULL,
    email              TEXT NOT NULL,
    password_hash      TEXT NOT NULL,
    master_key_wrapped TEXT NOT NULL,
    created_at         TEXT NOT NULL,
    last_login_at      TEXT,
    disabled           INTEGER NOT NULL DEFAULT 0 CHECK (disabled IN (0, 1))
);

CREATE TABLE IF NOT EXISTS products (
    id             TEXT PRIMARY KEY,
    name           TEXT NOT NULL,
    description    TEXT NOT NULL DEFAULT '',
    latest_version TEXT NOT NULL DEFAULT '',
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    id         TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE COLLATE NOCASE,
    document   TEXT NOT NULL DEFAULT '',
    phone      TEXT NOT NULL DEFAULT '',
    notes      TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS signing_keys (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    key_id                TEXT NOT NULL UNIQUE,
    alg                   TEXT NOT NULL DEFAULT 'Ed25519' CHECK (alg = 'Ed25519'),
    public_key            TEXT NOT NULL,
    status                TEXT NOT NULL CHECK (status IN ('ACTIVE', 'RETIRED', 'REVOKED')),
    encrypted_private_key TEXT NOT NULL,
    created_at            TEXT NOT NULL,
    retired_at            TEXT,
    revoked_at            TEXT,
    note                  TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_signing_keys_status ON signing_keys(status);

CREATE TABLE IF NOT EXISTS activation_requests (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id        TEXT NOT NULL UNIQUE,
    created_at        TEXT NOT NULL,
    imported_at       TEXT NOT NULL,
    product_id        TEXT NOT NULL REFERENCES products(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    product_version   TEXT NOT NULL,
    customer_name     TEXT NOT NULL,
    customer_email    TEXT NOT NULL,
    device_fingerprint TEXT NOT NULL,
    device_algorithm  TEXT NOT NULL,
    platform          TEXT NOT NULL,
    nonce             TEXT NOT NULL,
    request_sha256    TEXT NOT NULL,
    raw_json          TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'PENDING'
                      CHECK (status IN ('PENDING', 'APPROVED', 'DENIED', 'FULFILLED', 'CANCELLED')),
    customer_id       TEXT REFERENCES customers(id) ON UPDATE CASCADE ON DELETE SET NULL,
    license_id        TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE SET NULL,
    status_reason     TEXT NOT NULL DEFAULT '',
    status_updated_at TEXT,
    status_updated_by TEXT
);

CREATE INDEX IF NOT EXISTS idx_requests_status ON activation_requests(status);
CREATE INDEX IF NOT EXISTS idx_requests_product ON activation_requests(product_id);
CREATE INDEX IF NOT EXISTS idx_requests_customer ON activation_requests(customer_id);
CREATE INDEX IF NOT EXISTS idx_requests_fingerprint ON activation_requests(product_id, device_fingerprint);
CREATE INDEX IF NOT EXISTS idx_requests_created ON activation_requests(created_at);

CREATE TABLE IF NOT EXISTS licenses (
    id                     TEXT PRIMARY KEY,
    product_id             TEXT NOT NULL REFERENCES products(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    customer_id            TEXT REFERENCES customers(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    product_name           TEXT NOT NULL,
    holder_name            TEXT NOT NULL,
    holder_email           TEXT NOT NULL,
    device_fingerprint     TEXT NOT NULL,
    fingerprint_algorithm  TEXT NOT NULL,
    license_type           TEXT NOT NULL CHECK (license_type IN ('PERPETUAL', 'TEMPORARY')),
    status                 TEXT NOT NULL
                           CHECK (status IN ('PENDING', 'ACTIVE', 'SUSPENDED', 'REVOKED', 'REPLACED', 'EXPIRED', 'CANCELLED')),
    issued_at              TEXT NOT NULL,
    expires_at             TEXT,
    status_updated_at      TEXT NOT NULL,
    activation_id          TEXT NOT NULL UNIQUE,
    key_id                 TEXT NOT NULL REFERENCES signing_keys(key_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    request_id             TEXT REFERENCES activation_requests(request_id) ON UPDATE CASCADE ON DELETE SET NULL,
    replaces               TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    replaced_by            TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    features_json          TEXT NOT NULL,
    license_json           TEXT NOT NULL,
    notes                  TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_licenses_status ON licenses(status);
CREATE INDEX IF NOT EXISTS idx_licenses_product ON licenses(product_id);
CREATE INDEX IF NOT EXISTS idx_licenses_customer ON licenses(customer_id);
CREATE INDEX IF NOT EXISTS idx_licenses_fingerprint ON licenses(device_fingerprint);
CREATE INDEX IF NOT EXISTS idx_licenses_key ON licenses(key_id);
CREATE INDEX IF NOT EXISTS idx_licenses_request ON licenses(request_id);
CREATE INDEX IF NOT EXISTS idx_licenses_issued ON licenses(issued_at);
CREATE INDEX IF NOT EXISTS idx_licenses_expires ON licenses(expires_at);

CREATE TABLE IF NOT EXISTS support_cases (
    id                  TEXT PRIMARY KEY,
    customer_id         TEXT REFERENCES customers(id) ON UPDATE CASCADE ON DELETE SET NULL,
    license_id          TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE SET NULL,
    title               TEXT NOT NULL,
    description         TEXT NOT NULL DEFAULT '',
    case_type           TEXT NOT NULL DEFAULT 'GENERAL'
                        CHECK (case_type IN ('GENERAL', 'INSTALLATION', 'RECOVERY', 'REPLACEMENT', 'OTHER')),
    status              TEXT NOT NULL DEFAULT 'OPEN'
                        CHECK (status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED')),
    priority            TEXT NOT NULL DEFAULT 'NORMAL'
                        CHECK (priority IN ('LOW', 'NORMAL', 'HIGH', 'URGENT')),
    resolution          TEXT NOT NULL DEFAULT '',
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL,
    closed_at           TEXT,
    resolved_license_id TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_support_status ON support_cases(status);
CREATE INDEX IF NOT EXISTS idx_support_customer ON support_cases(customer_id);
CREATE INDEX IF NOT EXISTS idx_support_license ON support_cases(license_id);

CREATE TABLE IF NOT EXISTS activations (
    id                     TEXT PRIMARY KEY,
    license_id             TEXT NOT NULL UNIQUE REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    product_id             TEXT NOT NULL REFERENCES products(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    customer_id            TEXT REFERENCES customers(id) ON UPDATE CASCADE ON DELETE SET NULL,
    device_fingerprint     TEXT NOT NULL,
    algorithm              TEXT NOT NULL DEFAULT 'uol-hw-v1',
    status                 TEXT NOT NULL
                           CHECK (status IN ('PENDING', 'ACTIVE', 'SUSPENDED', 'REVOKED', 'REPLACED', 'EXPIRED', 'CANCELLED')),
    created_at             TEXT NOT NULL,
    activated_at           TEXT,
    deactivated_at         TEXT,
    updated_at             TEXT NOT NULL,
    support_case_id        TEXT REFERENCES support_cases(id) ON UPDATE CASCADE ON DELETE SET NULL,
    replaced_by_license_id TEXT REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE SET NULL
);

-- Garante no máximo uma ativação ACTIVE por licença (contrato §7).
CREATE UNIQUE INDEX IF NOT EXISTS uq_activation_active ON activations(license_id) WHERE status = 'ACTIVE';
CREATE INDEX IF NOT EXISTS idx_activations_status ON activations(status);
CREATE INDEX IF NOT EXISTS idx_activations_product ON activations(product_id);
CREATE INDEX IF NOT EXISTS idx_activations_customer ON activations(customer_id);
CREATE INDEX IF NOT EXISTS idx_activations_fingerprint ON activations(device_fingerprint);
CREATE INDEX IF NOT EXISTS idx_activations_created ON activations(created_at);

CREATE TABLE IF NOT EXISTS license_events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    license_id  TEXT NOT NULL REFERENCES licenses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    event_type  TEXT NOT NULL,
    from_status TEXT,
    to_status   TEXT,
    actor       TEXT NOT NULL,
    details     TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_license_events_license ON license_events(license_id, id);
CREATE INDEX IF NOT EXISTS idx_license_events_type ON license_events(event_type);
CREATE INDEX IF NOT EXISTS idx_license_events_created ON license_events(created_at);

-- Histórico é append-only: UPDATE/DELETE são bloqueados no próprio banco.
CREATE TRIGGER IF NOT EXISTS license_events_no_update
BEFORE UPDATE ON license_events
BEGIN
    SELECT RAISE(ABORT, 'license_events é append-only (UPDATE proibido)');
END;

CREATE TRIGGER IF NOT EXISTS license_events_no_delete
BEFORE DELETE ON license_events
BEGIN
    SELECT RAISE(ABORT, 'license_events é append-only (DELETE proibido)');
END;

CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    actor       TEXT NOT NULL,
    action      TEXT NOT NULL,
    entity_type TEXT NOT NULL DEFAULT '',
    entity_id   TEXT NOT NULL DEFAULT '',
    details     TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_log_action ON audit_log(action);
CREATE INDEX IF NOT EXISTS idx_audit_log_actor ON audit_log(actor);
CREATE INDEX IF NOT EXISTS idx_audit_log_entity ON audit_log(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_created ON audit_log(created_at);

CREATE TRIGGER IF NOT EXISTS audit_log_no_update
BEFORE UPDATE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit_log é append-only (UPDATE proibido)');
END;

CREATE TRIGGER IF NOT EXISTS audit_log_no_delete
BEFORE DELETE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit_log é append-only (DELETE proibido)');
END;

CREATE TABLE IF NOT EXISTS settings (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
