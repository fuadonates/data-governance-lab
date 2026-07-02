-- Marts de ANALYTICS que cruzan dominios (retail + finance + marketing + hr).
-- Generan linaje cross-esquema en OpenMetadata. Objetos: 3 vistas,
-- 1 materialized view, 1 stored procedure.

-- Headcount por departamento (dominio HR)
CREATE VIEW analytics.headcount_by_dept AS
SELECT d.dept_id, d.name AS department,
       count(*) FILTER (WHERE e.status = 'active')      AS active_headcount,
       count(*)                                          AS total_headcount,
       round(avg(e.salary) FILTER (WHERE e.salary > 0),2) AS avg_salary
FROM hr.departments d
LEFT JOIN hr.employees e ON e.dept_id = d.dept_id
GROUP BY d.dept_id, d.name;

-- Embudo de marketing (dominio MARKETING)
CREATE VIEW analytics.marketing_funnel AS
SELECT c.campaign_id, c.name AS campaign, c.channel,
       count(*) FILTER (WHERE ev.event_type = 'sent')  AS sent,
       count(*) FILTER (WHERE ev.event_type = 'open')  AS opens,
       count(*) FILTER (WHERE ev.event_type = 'click') AS clicks
FROM marketing.campaigns c
LEFT JOIN marketing.email_events ev ON ev.campaign_id = c.campaign_id
GROUP BY c.campaign_id, c.name, c.channel;

-- Ingresos por cliente uniendo retail + finance (dominio cruzado)
CREATE VIEW analytics.customer_revenue AS
SELECT cu.customer_id, cu.full_name, cu.country,
       count(DISTINCT i.invoice_id)              AS invoices,
       COALESCE(sum(i.total) FILTER (WHERE i.status = 'paid'),0) AS paid_revenue
FROM retail.customers cu
LEFT JOIN finance.invoices i ON i.customer_id = cu.customer_id
GROUP BY cu.customer_id, cu.full_name, cu.country;

-- Vista 360 del cliente como MATERIALIZED VIEW (retail + finance + marketing)
CREATE MATERIALIZED VIEW analytics.mv_customer_360 AS
SELECT cu.customer_id,
       cu.full_name,
       cu.email,
       cu.country,
       COALESCE(o.orders_count,0)   AS orders_count,
       COALESCE(i.invoices_count,0) AS invoices_count,
       COALESCE(i.paid_revenue,0)   AS paid_revenue,
       COALESCE(l.leads_count,0)    AS related_leads
FROM retail.customers cu
LEFT JOIN (SELECT customer_id, count(*) orders_count FROM retail.orders GROUP BY 1) o
       ON o.customer_id = cu.customer_id
LEFT JOIN (SELECT customer_id, count(*) invoices_count,
                  sum(total) FILTER (WHERE status='paid') paid_revenue
           FROM finance.invoices GROUP BY 1) i
       ON i.customer_id = cu.customer_id
LEFT JOIN (SELECT lower(split_part(email,'@',1)) k, count(*) leads_count
           FROM marketing.leads GROUP BY 1) l
       ON l.k = lower(split_part(cu.email,'@',1));

-- Stored procedure: refresca las materialized views del lab
CREATE PROCEDURE analytics.refresh_marts()
LANGUAGE plpgsql AS $$
BEGIN
    REFRESH MATERIALIZED VIEW finance.mv_revenue_by_month;
    REFRESH MATERIALIZED VIEW analytics.mv_customer_360;
END;
$$;
