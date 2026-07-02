-- Tabla/vista derivada para demostrar LINAJE en OpenMetadata.
-- customer_ltv se construye a partir de customers + orders + payments,
-- por lo que OM debe dibujar el linaje columna->columna hacia estas fuentes.

CREATE VIEW analytics.customer_ltv AS
SELECT
    c.customer_id,
    c.full_name,
    c.email,
    COUNT(DISTINCT o.order_id)      AS orders_count,
    COALESCE(SUM(p.amount), 0)      AS lifetime_value
FROM retail.customers c
LEFT JOIN retail.orders   o ON o.customer_id = c.customer_id
LEFT JOIN retail.payments p ON p.order_id    = o.order_id
GROUP BY c.customer_id, c.full_name, c.email;

-- Vista de calidad de ejemplo: ordenes sin pago asociado.
CREATE VIEW analytics.orders_without_payment AS
SELECT o.order_id, o.customer_id, o.order_date, o.status
FROM retail.orders o
LEFT JOIN retail.payments p ON p.order_id = o.order_id
WHERE p.payment_id IS NULL;
