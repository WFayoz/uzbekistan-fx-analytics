SELECT currency,
       COUNT(*)                AS total_records,
       MIN(rate_date)          AS first_date,
       MAX(rate_date)          AS last_date,
       ROUND(AVG(rate_uzs), 2) AS average_rate,
       MIN(rate_uzs)           AS min_rate,
       MAX(rate_uzs)           AS max_rate
FROM analytics.exchange_rates
GROUP BY currency
ORDER BY currency;

SELECT currency,
       DATE_TRUNC('month', rate_date)::date AS month,
       ROUND(AVG(rate_uzs), 2)              AS average_rate,
       MIN(rate_uzs)                        AS min_rate,
       MAX(rate_uzs)                        AS max_rate
FROM analytics.exchange_rates
GROUP BY currency, month
ORDER BY month, currency;

SELECT currency,
       EXTRACT(YEAR FROM rate_date)::int AS year,
       ROUND(AVG(rate_uzs), 2)           AS average_rate,
       MIN(rate_uzs)                     AS min_rate,
       MAX(rate_uzs)                     AS max_rate,
       COUNT(*)                          AS observations
FROM analytics.exchange_rates
WHERE rate_date >= DATE '2024-01-01'
GROUP BY currency, year
ORDER BY year, currency;

SELECT DISTINCT ON (currency) currency,
                              rate_date,
                              rate_uzs,
                              reported_change_uzs
FROM analytics.exchange_rates
ORDER BY currency, rate_date DESC;


WITH yearly_dates AS (SELECT currency,
                             EXTRACT(YEAR FROM rate_date)::int AS year,
                             MIN(rate_date)                    AS first_date,
                             MAX(rate_date)                    AS last_date
                      FROM analytics.exchange_rates
                      WHERE rate_date >= DATE '2024-01-01'
                      GROUP BY currency, year)
SELECT yd.currency,
       yd.year,
       first_rate.rate_uzs AS opening_rate,
       last_rate.rate_uzs  AS closing_rate,

       ROUND(
               (last_rate.rate_uzs - first_rate.rate_uzs)
                   / NULLIF(first_rate.rate_uzs, 0) * 100,
               2
       )                   AS change_percent

FROM yearly_dates yd

         JOIN analytics.exchange_rates first_rate
              ON first_rate.currency = yd.currency
                  AND first_rate.rate_date = yd.first_date

         JOIN analytics.exchange_rates last_rate
              ON last_rate.currency = yd.currency
                  AND last_rate.rate_date = yd.last_date

ORDER BY yd.year, yd.currency;