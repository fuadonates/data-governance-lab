-- Dominio HR: personas y remuneraciones. PII fuerte (national_id, salary, iban).
-- Objetos: enum, 3 tablas, 1 vista.
SELECT setseed(0.42);  -- random() reproducible

CREATE SCHEMA IF NOT EXISTS hr;

CREATE TYPE hr.employment_status AS ENUM ('active','on_leave','terminated');

CREATE TABLE hr.departments (
    dept_id      SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    cost_center  TEXT UNIQUE
);

CREATE TABLE hr.employees (
    employee_id  SERIAL PRIMARY KEY,
    first_name   TEXT NOT NULL,
    last_name    TEXT NOT NULL,
    national_id  TEXT,                       -- PII sensible (RUT)
    email        TEXT,                        -- PII
    phone        TEXT,                        -- PII
    dept_id      INT REFERENCES hr.departments(dept_id),
    manager_id   INT REFERENCES hr.employees(employee_id),
    salary       NUMERIC(12,2),               -- PII sensible
    hire_date    DATE,
    status       hr.employment_status         -- enum (valores normalizados)
);
CREATE INDEX ix_employees_dept ON hr.employees(dept_id);

CREATE TABLE hr.employee_bank_accounts (
    id           SERIAL PRIMARY KEY,
    employee_id  INT REFERENCES hr.employees(employee_id),
    iban         TEXT,                        -- PII sensible
    bank         TEXT
);

INSERT INTO hr.departments (name, cost_center) VALUES
 ('Engineering','CC-100'), ('Data','CC-101'), ('Finance','CC-200'),
 ('Marketing','CC-300'), ('Sales','CC-400'), ('People','CC-500'),
 ('Operations','CC-600'), ('Support','CC-700');

-- ~800 empleados con pools de nombres
INSERT INTO hr.employees (first_name, last_name, national_id, email, phone, dept_id, salary, hire_date, status)
SELECT
    (ARRAY['Ana','Bruno','Carla','Diego','Elena','Felipe','Gabriela','Hector','Ivana','Jorge','Karina','Luis','Maria','Nicolas','Paula','Rodrigo','Sofia','Tomas','Valentina','Ximena'])[1+floor(random()*20)::int],
    (ARRAY['Rojas','Diaz','Nunez','Soto','Vera','Munoz','Paz','Lara','Cruz','Pena','Silva','Fuentes','Gomez','Ruiz','Torres','Castro','Reyes','Flores','Vega','Morales'])[1+floor(random()*20)::int],
    'RUT-' || (10000000+floor(random()*9999999)::int)::text || '-' || floor(random()*10)::int,
    'emp' || g || '@empresa.example.com',
    '+56 9 ' || (1000+floor(random()*8999)::int)::text || ' ' || (1000+floor(random()*8999)::int)::text,
    1+floor(random()*8)::int,
    round((600000 + random()*4200000)::numeric, 2),
    DATE '2018-01-01' + (floor(random()*2900)::int),
    (ARRAY['active','active','active','on_leave','terminated']::hr.employment_status[])[1+floor(random()*5)::int]
FROM generate_series(1,800) g;

UPDATE hr.employees SET manager_id = 1 + floor(random()*20)::int WHERE employee_id > 20;
UPDATE hr.employees SET salary = NULL       WHERE employee_id IN (7, 33, 88, 512);  -- salarios nulos
UPDATE hr.employees SET national_id = NULL  WHERE employee_id IN (5, 50, 640);       -- PII faltante
UPDATE hr.employees SET salary = -1         WHERE employee_id = 99;                  -- salario negativo (mal dato)

INSERT INTO hr.employee_bank_accounts (employee_id, iban, bank)
SELECT employee_id,
       'CL' || lpad(floor(random()*10000000000000000)::bigint::text, 20, '0'),
       (ARRAY['BancoEstado','BCI','Santander','Chile','Itau'])[1+floor(random()*5)::int]
FROM hr.employees
WHERE status <> 'terminated';

-- Vista de dominio
CREATE VIEW hr.v_active_employees AS
SELECT e.employee_id, e.first_name, e.last_name, d.name AS department, e.salary
FROM hr.employees e
JOIN hr.departments d ON d.dept_id = e.dept_id
WHERE e.status = 'active';
