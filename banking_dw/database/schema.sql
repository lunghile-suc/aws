-- =============================================
-- BANKING DATA WAREHOUSE - SOURCE SCHEMA
-- Database: SQLite
-- =============================================

-- 1. CUSTOMER TABLE
CREATE TABLE IF NOT EXISTS customer (
    customer_id       TEXT PRIMARY KEY,
    first_name        TEXT NOT NULL,
    last_name         TEXT NOT NULL,
    id_number         TEXT UNIQUE NOT NULL,
    date_of_birth     TEXT NOT NULL,
    gender            TEXT NOT NULL,
    email             TEXT UNIQUE NOT NULL,
    phone_number      TEXT NOT NULL,
    address           TEXT,
    city              TEXT,
    province          TEXT,
    customer_since    TEXT NOT NULL,
    customer_status   TEXT NOT NULL DEFAULT 'Active'
);

-- 2. ACCOUNTS TABLE
CREATE TABLE IF NOT EXISTS accounts (
    account_id        TEXT PRIMARY KEY,
    customer_id       TEXT NOT NULL,
    account_number    TEXT UNIQUE NOT NULL,
    account_type      TEXT NOT NULL,
    account_status    TEXT NOT NULL DEFAULT 'Active',
    opening_date      TEXT NOT NULL,
    current_balance   REAL NOT NULL DEFAULT 0.00,
    currency          TEXT NOT NULL DEFAULT 'ZAR',
    branch_code       TEXT,

    -- Relationship back to customer
    FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
);

-- 3. PAYMENT_MASTER TABLE
CREATE TABLE IF NOT EXISTS payment_master (
    payment_id            TEXT PRIMARY KEY,
    account_id            TEXT NOT NULL,
    customer_id           TEXT NOT NULL,
    transaction_date      TEXT NOT NULL,
    value_date            TEXT NOT NULL,
    transaction_type      TEXT NOT NULL,
    debit_credit          TEXT NOT NULL,
    amount                REAL NOT NULL,
    currency              TEXT NOT NULL DEFAULT 'ZAR',
    beneficiary_name      TEXT,
    beneficiary_account   TEXT,
    reference             TEXT,
    status                TEXT NOT NULL DEFAULT 'Processed',
    channel               TEXT NOT NULL,

    -- Relationships
    FOREIGN KEY (customer_id) REFERENCES customer(customer_id),
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

-- 4. TRADE TABLE
CREATE TABLE IF NOT EXISTS trade (
    trade_id              TEXT PRIMARY KEY,
    customer_id           TEXT NOT NULL,
    account_id            TEXT NOT NULL,
    trade_type            TEXT NOT NULL,
    trade_date            TEXT NOT NULL,
    value_date            TEXT NOT NULL,
    amount                REAL NOT NULL,
    currency              TEXT NOT NULL,
    counterparty_name     TEXT,
    counterparty_country  TEXT,
    exchange_rate         REAL,
    zar_equivalent        REAL,
    status                TEXT NOT NULL DEFAULT 'Open',
    trade_reference       TEXT,

    -- Relationships
    FOREIGN KEY (customer_id) REFERENCES customer(customer_id),
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

-- 5. REPORTING TABLE
CREATE TABLE IF NOT EXISTS reporting (
    report_id             TEXT PRIMARY KEY,
    payment_id            TEXT NOT NULL,
    customer_id           TEXT NOT NULL,
    report_date           TEXT NOT NULL,
    report_type           TEXT NOT NULL,
    transaction_amount    REAL NOT NULL,
    currency              TEXT NOT NULL DEFAULT 'ZAR',
    threshold_flag        TEXT NOT NULL DEFAULT 'N',
    submission_status     TEXT NOT NULL DEFAULT 'Pending',
    remarks               TEXT,

    -- Relationships
    FOREIGN KEY (payment_id) REFERENCES payment_master(payment_id),
    FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
);