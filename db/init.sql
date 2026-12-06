-- PayGuard database setup. Runs once, the first time the database starts.

-- The stores allowed to take payments
CREATE TABLE merchants (
    merchant_id TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    status      TEXT NOT NULL
);

-- Every payment the service processes
CREATE TABLE transactions (
    id             SERIAL PRIMARY KEY,
    transaction_id TEXT NOT NULL,
    merchant_id    TEXT NOT NULL,
    amount         NUMERIC(12, 2) NOT NULL,
    currency       TEXT NOT NULL,
    status         TEXT NOT NULL,
    response_code  TEXT NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- The same four merchants you had in main.py
INSERT INTO merchants (merchant_id, name, status) VALUES
    ('M1001', 'ABC Electronics',  'ACTIVE'),
    ('M1002', 'XYZ Retail',       'ACTIVE'),
    ('M1003', 'Global Store',     'SUSPENDED'),
    ('M1004', 'Charlotte Coffee', 'ACTIVE');