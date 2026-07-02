-- Datos de muestra. Incluye problemas de calidad INTENCIONALES para que las
-- herramientas de data quality (perfilado de OpenMetadata / Soda / GX) tengan
-- algo que detectar:
--   * emails nulos (customers 4, 9)
--   * email duplicado (customers 2 y 12 comparten el mismo)
--   * precio unitario negativo (products SKU-008)
--   * status no normalizado (PAID / paid / Paid / cancelled)
--   * un payment con amount NULL (order 7)

INSERT INTO retail.customers (full_name, email, phone, country) VALUES
 ('Ana Rojas',        'ana.rojas@example.com',    '+56 9 1111 1111', 'CL'),
 ('Bruno Diaz',       'bruno.diaz@example.com',   '+56 9 2222 2222', 'CL'),
 ('Carla Nunez',      'carla.nunez@example.com',  '+54 9 3333 3333', 'AR'),
 ('Diego Soto',        NULL,                      '+56 9 4444 4444', 'CL'),  -- email nulo
 ('Elena Vera',       'elena.vera@example.com',   NULL,              'PE'),
 ('Felipe Munoz',     'felipe.munoz@example.com', '+56 9 6666 6666', 'CL'),
 ('Gabriela Paz',     'gabriela.paz@example.com', '+57 300 777 7777','CO'),
 ('Hector Lara',      'hector.lara@example.com',  '+56 9 8888 8888', 'CL'),
 ('Ivana Cruz',        NULL,                      '+52 55 9999 9999','MX'),  -- email nulo
 ('Jorge Pena',       'jorge.pena@example.com',   '+56 9 1010 1010', 'CL'),
 ('Karina Silva',     'karina.silva@example.com', '+56 9 1212 1212', 'CL'),
 ('Luis Fuentes',     'bruno.diaz@example.com',   '+56 9 1313 1313', 'CL'),  -- email duplicado
 ('Maria Gomez',      'maria.gomez@example.com',  '+51 9 1414 1414', 'PE'),
 ('Nicolas Ruiz',     'nicolas.ruiz@example.com', '+56 9 1515 1515', 'CL');

INSERT INTO retail.products (sku, name, category, unit_price) VALUES
 ('SKU-001', 'Teclado mecanico',       'Perifericos', 39990.00),
 ('SKU-002', 'Mouse inalambrico',      'Perifericos', 15990.00),
 ('SKU-003', 'Monitor 27 4K',          'Monitores',  289990.00),
 ('SKU-004', 'Notebook 14 i5',         'Computadores', 649990.00),
 ('SKU-005', 'Webcam 1080p',           'Perifericos', 29990.00),
 ('SKU-006', 'Silla ergonomica',       'Mobiliario', 119990.00),
 ('SKU-007', 'Audifonos over-ear',     'Audio',       59990.00),
 ('SKU-008', 'Cable HDMI 2m',          'Accesorios',   -4990.00),  -- precio negativo (mal dato)
 ('SKU-009', 'Hub USB-C 7 en 1',       'Accesorios',   34990.00),
 ('SKU-010', 'Microfono condensador',  'Audio',        89990.00);

INSERT INTO retail.orders (customer_id, order_date, status) VALUES
 (1, '2026-05-02', 'PAID'),
 (2, '2026-05-03', 'paid'),
 (3, '2026-05-05', 'Paid'),
 (4, '2026-05-06', 'PENDING'),
 (5, '2026-05-10', 'PAID'),
 (6, '2026-05-11', 'cancelled'),
 (7, '2026-05-12', 'PAID'),
 (8, '2026-05-15', 'PAID'),
 (10,'2026-05-18', 'PENDING'),
 (11,'2026-05-20', 'PAID');

INSERT INTO retail.order_items (order_id, product_id, quantity, unit_price) VALUES
 (1, 1, 1, 39990.00),
 (1, 2, 2, 15990.00),
 (2, 3, 1, 289990.00),
 (3, 4, 1, 649990.00),
 (4, 5, 1, 29990.00),
 (5, 6, 1, 119990.00),
 (5, 7, 1, 59990.00),
 (6, 8, 3, -4990.00),
 (7, 9, 2, 34990.00),
 (8,10, 1, 89990.00),
 (9, 1, 1, 39990.00),
 (10,2, 4, 15990.00);

INSERT INTO retail.payments (order_id, amount, method, paid_at) VALUES
 (1, 71970.00,  'credit_card', '2026-05-02 10:05:00+00'),
 (2, 289990.00, 'debit_card',  '2026-05-03 12:30:00+00'),
 (3, 649990.00, 'transfer',    '2026-05-05 09:00:00+00'),
 (5, 179980.00, 'credit_card', '2026-05-10 18:20:00+00'),
 (7,  NULL,     'credit_card', '2026-05-12 08:15:00+00'),  -- amount nulo (mal dato)
 (8, 89990.00,  'transfer',    '2026-05-15 15:45:00+00');
-- Ordenes 4, 6, 9 y 10 quedan a proposito SIN pago (alimentan la vista
-- analytics.orders_without_payment).
