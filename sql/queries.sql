-- BI Dashboard - star schema SQL (SQLite)

-- 1. Monthly revenue (date dim join)
SELECT d.year, d.month, d.month_name,
       ROUND(SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0)), 2) AS revenue,
       ROUND(SUM(f.quantity * (p.list_price*(1-f.discount_pct/100.0) - p.standard_cost)), 2) AS profit
FROM fact_sales f
JOIN dim_date   d ON d.date_id = f.date_id
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 2. Product segment contribution
SELECT p.segment, p.category,
       ROUND(SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0)), 2) AS revenue,
       ROUND(100.0 * SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0))
             / (SELECT SUM(f2.quantity * p2.list_price * (1 - f2.discount_pct/100.0))
                FROM fact_sales f2 JOIN dim_product p2 ON p2.product_id=f2.product_id), 2) AS pct_total
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.segment, p.category
ORDER BY revenue DESC;

-- 3. Region × quarter revenue (pivot-ready)
SELECT r.country, r.region, d.quarter,
       ROUND(SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0)), 2) AS revenue
FROM fact_sales f
JOIN dim_date d ON d.date_id = f.date_id
JOIN dim_region r ON r.region_id = f.region_id
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY r.country, r.region, d.quarter
ORDER BY d.quarter, revenue DESC;

-- 4. YoY growth with LAG window function
WITH yearly AS (
  SELECT d.year AS yr,
         SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0)) AS revenue
  FROM fact_sales f
  JOIN dim_date d ON d.date_id = f.date_id
  JOIN dim_product p ON p.product_id = f.product_id
  GROUP BY d.year
)
SELECT yr, ROUND(revenue, 2) AS revenue,
       ROUND(100.0*(revenue - LAG(revenue) OVER (ORDER BY yr))/LAG(revenue) OVER (ORDER BY yr), 2) AS yoy_pct
FROM yearly
ORDER BY yr;

-- 5. Weekend vs weekday revenue (date-dim flag)
SELECT CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       ROUND(SUM(f.quantity * p.list_price * (1 - f.discount_pct/100.0)), 2) AS revenue,
       COUNT(DISTINCT f.order_id) AS orders
FROM fact_sales f
JOIN dim_date d ON d.date_id = f.date_id
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY d.is_weekend;
