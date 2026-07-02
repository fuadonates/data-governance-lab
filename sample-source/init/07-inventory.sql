-- Dominio INVENTORY: proveedores, bodegas, stock y ordenes de compra.
-- FK cross-esquema hacia retail.products. Objetos: 5 tablas, 1 vista.
SELECT setseed(0.29);

CREATE SCHEMA IF NOT EXISTS inventory;

CREATE TABLE inventory.suppliers (
    supplier_id  SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    country      TEXT,
    email        TEXT                  -- contacto (PII de negocio)
);

CREATE TABLE inventory.warehouses (
    warehouse_id SERIAL PRIMARY KEY,
    code         TEXT UNIQUE NOT NULL,
    city         TEXT
);

CREATE TABLE inventory.stock_levels (
    id           SERIAL PRIMARY KEY,
    product_id   INT REFERENCES retail.products(product_id),   -- cross-schema
    warehouse_id INT REFERENCES inventory.warehouses(warehouse_id),
    quantity     INT,
    reorder_point INT DEFAULT 10,
    updated_at   TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE inventory.purchase_orders (
    po_id        SERIAL PRIMARY KEY,
    supplier_id  INT REFERENCES inventory.suppliers(supplier_id),
    order_date   DATE,
    status       TEXT                  -- open / received / cancelled (sin normalizar)
);

CREATE TABLE inventory.purchase_order_lines (
    po_line_id   SERIAL PRIMARY KEY,
    po_id        INT REFERENCES inventory.purchase_orders(po_id),
    product_id   INT REFERENCES retail.products(product_id),
    quantity     INT,
    unit_cost    NUMERIC(12,2)
);

INSERT INTO inventory.suppliers (name, country, email)
SELECT 'Proveedor ' || g,
       (ARRAY['CL','CN','US','DE','BR'])[1+floor(random()*5)::int],
       'ventas' || g || '@proveedor.example.com'
FROM generate_series(1,60) g;

INSERT INTO inventory.warehouses (code, city) VALUES
 ('WH-STGO','Santiago'), ('WH-VALP','Valparaiso'), ('WH-CONC','Concepcion'),
 ('WH-ANTO','Antofagasta'), ('WH-TEMU','Temuco'), ('WH-LASE','La Serena'),
 ('WH-PMON','Puerto Montt'), ('WH-IQUI','Iquique');

-- stock por cada producto en cada bodega (10 x 8 = 80)
INSERT INTO inventory.stock_levels (product_id, warehouse_id, quantity)
SELECT p.product_id, w.warehouse_id, floor(random()*200)::int
FROM retail.products p CROSS JOIN inventory.warehouses w;

-- ~500 ordenes de compra
INSERT INTO inventory.purchase_orders (supplier_id, order_date, status)
SELECT 1+floor(random()*60)::int,
       DATE '2026-01-01' + (floor(random()*180)::int),
       (ARRAY['open','received','received','cancelled'])[1+floor(random()*4)::int]
FROM generate_series(1,500);

INSERT INTO inventory.purchase_order_lines (po_id, product_id, quantity, unit_cost)
SELECT po.po_id, 1+floor(random()*10)::int, 1+floor(random()*50)::int,
       round((1000 + random()*80000)::numeric, 2)
FROM inventory.purchase_orders po,
     generate_series(1, 1+floor(random()*4)::int);

-- Problemas plantados
UPDATE inventory.stock_levels SET quantity = -5 WHERE id IN (3, 44);      -- stock negativo
UPDATE inventory.suppliers SET email = NULL WHERE supplier_id IN (7, 21); -- contacto faltante

-- Vista de dominio: productos bajo el punto de reorden
CREATE VIEW inventory.v_low_stock AS
SELECT s.warehouse_id, w.code AS warehouse, s.product_id, p.name AS product,
       s.quantity, s.reorder_point
FROM inventory.stock_levels s
JOIN inventory.warehouses w ON w.warehouse_id = s.warehouse_id
JOIN retail.products p       ON p.product_id   = s.product_id
WHERE s.quantity < s.reorder_point;
