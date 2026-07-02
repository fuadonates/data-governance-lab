-- Dominio FINANCE: facturacion y transacciones. FK cross-esquema hacia
-- retail.customers. Objetos: enum, 4 tablas, 1 funcion, 1 materialized view.
SELECT setseed(0.17);

CREATE SCHEMA IF NOT EXISTS finance;

CREATE TYPE finance.invoice_status AS ENUM ('draft','sent','paid','overdue','void');

CREATE TABLE finance.accounts (
    account_id   SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    type         TEXT,                 -- asset / liability / revenue / expense
    currency     CHAR(3) DEFAULT 'CLP'
);

CREATE TABLE finance.invoices (
    invoice_id   SERIAL PRIMARY KEY,
    customer_id  INT REFERENCES retail.customers(customer_id),  -- cross-schema
    issued_date  DATE NOT NULL,
    due_date     DATE,
    status       finance.invoice_status,
    total        NUMERIC(12,2)
);
CREATE INDEX ix_invoices_customer ON finance.invoices(customer_id);

CREATE TABLE finance.invoice_lines (
    line_id      SERIAL PRIMARY KEY,
    invoice_id   INT REFERENCES finance.invoices(invoice_id),
    description  TEXT,
    quantity     INT,
    unit_price   NUMERIC(12,2),
    amount       NUMERIC(12,2)
);

CREATE TABLE finance.transactions (
    txn_id       SERIAL PRIMARY KEY,
    account_id   INT REFERENCES finance.accounts(account_id),
    invoice_id   INT REFERENCES finance.invoices(invoice_id),
    amount       NUMERIC(12,2),
    method       TEXT,
    txn_ts       TIMESTAMPTZ
);

INSERT INTO finance.accounts (name, type, currency) VALUES
 ('Caja','asset','CLP'), ('Banco','asset','CLP'), ('Ventas','revenue','CLP'),
 ('IVA debito','liability','CLP'), ('Gastos','expense','CLP'), ('Ventas USD','revenue','USD');

-- ~1500 facturas
INSERT INTO finance.invoices (customer_id, issued_date, due_date, status, total)
SELECT
    1+floor(random()*14)::int,
    DATE '2026-01-01' + (floor(random()*180)::int),
    DATE '2026-01-01' + (floor(random()*180)::int) + 30,
    (ARRAY['draft','sent','paid','paid','overdue','void']::finance.invoice_status[])[1+floor(random()*6)::int],
    round((10000 + random()*990000)::numeric, 2)
FROM generate_series(1,1500);

-- ~3-4k lineas
INSERT INTO finance.invoice_lines (invoice_id, description, quantity, unit_price, amount)
SELECT i.invoice_id, 'Item ' || g, q.quantity,
       round((COALESCE(i.total,0) / GREATEST(q.quantity,1))::numeric, 2),
       i.total
FROM finance.invoices i
CROSS JOIN LATERAL (SELECT 1+floor(random()*5)::int AS quantity) q,
     generate_series(1, 1+floor(random()*3)::int) g;

-- ~6000 transacciones
INSERT INTO finance.transactions (account_id, invoice_id, amount, method, txn_ts)
SELECT
    1+floor(random()*6)::int,
    CASE WHEN random() < 0.8 THEN 1+floor(random()*1500)::int ELSE NULL END,
    round((random()*500000)::numeric, 2),
    (ARRAY['transfer','credit_card','debit_card','cash'])[1+floor(random()*4)::int],
    (TIMESTAMPTZ '2026-01-01' + (random()*180 || ' days')::interval)
FROM generate_series(1,6000);

-- Problemas plantados
UPDATE finance.invoices SET total = NULL WHERE invoice_id IN (11, 222, 900);      -- total nulo
UPDATE finance.invoices SET due_date = issued_date - 5 WHERE invoice_id = 42;      -- vencimiento < emision
UPDATE finance.transactions SET amount = -9999 WHERE txn_id = 100;                 -- monto negativo

-- Funcion de dominio: saldo pendiente de una factura
CREATE FUNCTION finance.fn_invoice_balance(p_invoice_id INT)
RETURNS NUMERIC LANGUAGE sql STABLE AS $$
    SELECT COALESCE((SELECT total FROM finance.invoices WHERE invoice_id = p_invoice_id), 0)
         - COALESCE((SELECT SUM(amount) FROM finance.transactions WHERE invoice_id = p_invoice_id), 0);
$$;

-- Materialized view: ingresos por mes (para linaje)
CREATE MATERIALIZED VIEW finance.mv_revenue_by_month AS
SELECT date_trunc('month', issued_date)::date AS month,
       count(*)                                AS invoices,
       COALESCE(sum(total),0)                  AS revenue
FROM finance.invoices
WHERE status = 'paid'
GROUP BY 1
ORDER BY 1;
