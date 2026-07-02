-- Dominio MARKETING: campanas, leads y eventos de email. Tipos variados:
-- enum, jsonb, numeric. PII en leads (email, full_name). Objetos: enum, 3 tablas.
SELECT setseed(0.73);

CREATE SCHEMA IF NOT EXISTS marketing;

CREATE TYPE marketing.channel AS ENUM ('email','social','search','referral','display');

CREATE TABLE marketing.campaigns (
    campaign_id  SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    channel      marketing.channel,
    start_date   DATE,
    end_date     DATE,
    budget       NUMERIC(12,2)
);

CREATE TABLE marketing.leads (
    lead_id      SERIAL PRIMARY KEY,
    email        TEXT,                 -- PII
    full_name    TEXT,                 -- PII
    source       marketing.channel,
    score        INT,                  -- 0..100 (algunos fuera de rango)
    created_at   TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE marketing.email_events (
    event_id     UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    lead_id      INT REFERENCES marketing.leads(lead_id),
    campaign_id  INT REFERENCES marketing.campaigns(campaign_id),
    event_type   TEXT,                 -- sent / open / click / bounce / unsubscribe
    occurred_at  TIMESTAMPTZ,
    payload      JSONB
);
CREATE INDEX ix_email_events_lead ON marketing.email_events(lead_id);

-- 40 campanas
INSERT INTO marketing.campaigns (name, channel, start_date, end_date, budget)
SELECT 'Campaign ' || g,
       (ARRAY['email','social','search','referral','display']::marketing.channel[])[1+floor(random()*5)::int],
       DATE '2026-01-01' + (floor(random()*120)::int),
       DATE '2026-01-01' + (floor(random()*120)::int) + 30,
       round((100000 + random()*4900000)::numeric, 2)
FROM generate_series(1,40) g;

-- ~3000 leads
INSERT INTO marketing.leads (email, full_name, source, score, created_at)
SELECT
    'lead' || g || '@prospecto.example.com',
    (ARRAY['Ana','Bruno','Carla','Diego','Elena','Felipe','Gabriela','Hector'])[1+floor(random()*8)::int]
      || ' ' ||
    (ARRAY['Rojas','Diaz','Nunez','Soto','Vera','Munoz','Paz','Lara'])[1+floor(random()*8)::int],
    (ARRAY['email','social','search','referral','display']::marketing.channel[])[1+floor(random()*5)::int],
    floor(random()*100)::int,
    (TIMESTAMPTZ '2026-01-01' + (random()*150 || ' days')::interval)
FROM generate_series(1,3000) g;

-- ~15000 eventos de email con payload jsonb
INSERT INTO marketing.email_events (lead_id, campaign_id, event_type, occurred_at, payload)
SELECT
    1+floor(random()*3000)::int,
    1+floor(random()*40)::int,
    (ARRAY['sent','open','click','bounce','unsubscribe'])[1+floor(random()*5)::int],
    (TIMESTAMPTZ '2026-01-01' + (random()*160 || ' days')::interval),
    jsonb_build_object('device', (ARRAY['mobile','desktop','tablet'])[1+floor(random()*3)::int],
                       'country', (ARRAY['CL','AR','PE','CO','MX'])[1+floor(random()*5)::int])
FROM generate_series(1,15000);

-- Problemas plantados
UPDATE marketing.leads SET email = NULL WHERE lead_id % 250 = 0;         -- ~12 emails nulos
UPDATE marketing.leads SET score = 150 WHERE lead_id IN (10, 2000);      -- score fuera de rango (>100)
UPDATE marketing.leads SET email = 'lead1@prospecto.example.com' WHERE lead_id = 3000;  -- email duplicado
