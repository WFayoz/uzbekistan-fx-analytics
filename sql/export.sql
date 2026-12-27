SELECT
    *,
    EXTRACT(YEAR FROM rate_date)::int AS year,
    DATE_TRUNC('month', rate_date)::date AS month_start
FROM analytics.v_fx_daily
ORDER BY rate_date, currency;