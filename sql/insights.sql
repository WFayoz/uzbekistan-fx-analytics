WITH summary AS (
    SELECT
        currency,
        COUNT(*) AS observations,
        ROUND(AVG(rate_uzs), 2) AS average_rate,
        MIN(rate_uzs) AS min_rate,
        MAX(rate_uzs) AS max_rate,
        ROUND(STDDEV_SAMP(change_percent), 4)
            AS volatility
    FROM analytics.v_fx_daily
    GROUP BY currency
),
latest AS (
    SELECT DISTINCT ON (currency)
        currency,
        rate_date,
        rate_uzs,
        ROUND(index_100 - 100, 2) AS total_change_pct
    FROM analytics.v_fx_daily
    ORDER BY currency, rate_date DESC
)
SELECT
    s.*,
    l.rate_uzs AS latest_rate,
    l.total_change_pct,
    l.rate_date AS latest_date
FROM summary s
JOIN latest l USING (currency)
ORDER BY s.volatility DESC;