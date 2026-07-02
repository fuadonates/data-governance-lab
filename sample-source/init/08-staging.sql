-- Dominio STAGING: datos crudos recien ingestados (aun sin limpiar). Muestra
-- una tabla PARTICIONADA por rango de fecha y datos deliberadamente sucios.
SELECT setseed(0.61);

CREATE SCHEMA IF NOT EXISTS staging;

-- Datos crudos tipo CSV: todo texto, formatos inconsistentes.
CREATE TABLE staging.raw_orders (
    raw_id         SERIAL PRIMARY KEY,
    order_ref      TEXT,
    customer_email TEXT,               -- PII, con mayusculas/espacios/nulos
    amount_text    TEXT,               -- montos como texto: "1.234,56", "N/A", ""
    order_status   TEXT,               -- PAID / paid / P / ""
    ingested_at    TIMESTAMPTZ DEFAULT now()
);

INSERT INTO staging.raw_orders (order_ref, customer_email, amount_text, order_status)
SELECT
    'ORD-' || lpad(g::text, 6, '0'),
    (ARRAY['  Ana.Rojas@Example.com ','bruno.diaz@example.com','CARLA@EXAMPLE.COM','', NULL])[1+floor(random()*5)::int],
    (ARRAY['1.234,56','999','N/A','','45000.00','-30'])[1+floor(random()*6)::int],
    (ARRAY['PAID','paid','P','','PENDING'])[1+floor(random()*5)::int]
FROM generate_series(1,500) g;

-- Tabla PARTICIONADA por rango mensual (variedad de objeto en el catalogo).
CREATE TABLE staging.raw_web_events (
    event_id     UUID DEFAULT gen_random_uuid(),
    session_id   TEXT,
    url          TEXT,
    occurred_at  TIMESTAMPTZ NOT NULL,
    props        JSONB,
    PRIMARY KEY (event_id, occurred_at)
) PARTITION BY RANGE (occurred_at);

CREATE TABLE staging.raw_web_events_2026_01 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
CREATE TABLE staging.raw_web_events_2026_02 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
CREATE TABLE staging.raw_web_events_2026_03 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');
CREATE TABLE staging.raw_web_events_2026_04 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');
CREATE TABLE staging.raw_web_events_2026_05 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-05-01') TO ('2026-06-01');
CREATE TABLE staging.raw_web_events_2026_06 PARTITION OF staging.raw_web_events FOR VALUES FROM ('2026-06-01') TO ('2026-07-01');
CREATE TABLE staging.raw_web_events_default PARTITION OF staging.raw_web_events DEFAULT;

-- ~20000 eventos web repartidos en las particiones
INSERT INTO staging.raw_web_events (session_id, url, occurred_at, props)
SELECT
    md5(random()::text),
    (ARRAY['/','/products','/cart','/checkout','/search','/account'])[1+floor(random()*6)::int],
    (TIMESTAMPTZ '2026-01-01' + (random()*180 || ' days')::interval),
    jsonb_build_object('referrer', (ARRAY['google','direct','email','social'])[1+floor(random()*4)::int],
                       'ms', floor(random()*5000)::int)
FROM generate_series(1,20000);
