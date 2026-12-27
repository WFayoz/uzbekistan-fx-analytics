CREATE OR REPLACE VIEW analytics.v_fx_daily AS

WITH base AS (SELECT currency,
                     rate_date,
                     rate_uzs,
                     reported_change_uzs,

                     LAG(rate_uzs) OVER (
                         PARTITION BY currency
                         ORDER BY rate_date
                         ) AS previous_rate,

                     FIRST_VALUE(rate_uzs) OVER (
                         PARTITION BY currency
                         ORDER BY rate_date
                         ) AS base_rate,

                     AVG(rate_uzs) OVER (
                         PARTITION BY currency
                         ORDER BY rate_date
                         RANGE BETWEEN INTERVAL '6 days' PRECEDING
                             AND CURRENT ROW
                         ) AS ma_7,

                     AVG(rate_uzs) OVER (
                         PARTITION BY currency
                         ORDER BY rate_date
                         RANGE BETWEEN INTERVAL '29 days' PRECEDING
                             AND CURRENT ROW
                         ) AS ma_30

              FROM analytics.exchange_rates

              WHERE rate_date >= DATE '2024-01-01')

SELECT currency,
       rate_date,
       rate_uzs,
       reported_change_uzs,
       previous_rate,

       ROUND(
               rate_uzs - previous_rate, 4
       )               AS change_uzs,

       ROUND(
               (rate_uzs - previous_rate)
                   / NULLIF(previous_rate, 0) * 100,
               4
       )               AS change_percent,

       ROUND(
               rate_uzs / NULLIF(base_rate, 0) * 100,
               4
       )               AS index_100,

       ROUND(ma_7, 4)  AS moving_avg_7,
       ROUND(ma_30, 4) AS moving_avg_30

FROM base;

SELECT *
FROM analytics.v_fx_daily
ORDER BY rate_date DESC, currency
LIMIT 20;

WITH ranked AS (SELECT currency,
                       rate_date,
                       rate_uzs,
                       change_percent,

                       ROW_NUMBER() OVER (
                           PARTITION BY currency
                           ORDER BY ABS(change_percent) DESC, rate_date
                           ) AS rank

                FROM analytics.v_fx_daily
                WHERE change_percent IS NOT NULL)

SELECT *
FROM ranked
WHERE rank <= 5
ORDER BY currency, rank;
SELECT currency,
       DATE_TRUNC('month', rate_date)::date AS month,
       COUNT(change_percent)                AS observations,

       ROUND(
               STDDEV_SAMP(change_percent), 4
       )                                    AS volatility

FROM analytics.v_fx_daily

WHERE change_percent IS NOT NULL

GROUP BY currency, month
ORDER BY month, currency;