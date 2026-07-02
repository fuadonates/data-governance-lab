-- Fuente de datos de muestra para el laboratorio de data governance.
-- Dominio: retail / e-commerce. Pensado para practicar catalogacion, PII,
-- calidad de datos y linaje con OpenMetadata.

CREATE SCHEMA IF NOT EXISTS retail;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Clientes: contiene PII (email, phone) para practicar clasificacion/tags.
CREATE TABLE retail.customers (
    customer_id  SERIAL PRIMARY KEY,
    full_name    TEXT NOT NULL,
    email        TEXT,                 -- PII; a proposito hay nulos y duplicados
    phone        TEXT,                 -- PII
    country      TEXT,
    created_at   TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE retail.products (
    product_id   SERIAL PRIMARY KEY,
    sku          TEXT UNIQUE NOT NULL,
    name         TEXT NOT NULL,
    category     TEXT,
    unit_price   NUMERIC(10,2)         -- a proposito hay un precio negativo
);

CREATE TABLE retail.orders (
    order_id     SERIAL PRIMARY KEY,
    customer_id  INT REFERENCES retail.customers(customer_id),
    order_date   DATE NOT NULL,
    status       TEXT                  -- valores no normalizados (PAID/paid/Paid)
);

CREATE TABLE retail.order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id      INT REFERENCES retail.orders(order_id),
    product_id    INT REFERENCES retail.products(product_id),
    quantity      INT NOT NULL,
    unit_price    NUMERIC(10,2)
);

CREATE TABLE retail.payments (
    payment_id   SERIAL PRIMARY KEY,
    order_id     INT REFERENCES retail.orders(order_id),
    amount       NUMERIC(10,2),
    method       TEXT,
    paid_at      TIMESTAMPTZ
);
