CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS analytics.exchange_rates (
    currency VARCHAR(3) NOT NULL,
    rate_date DATE NOT NULL,
    nominal INTEGER NOT NULL,
    official_rate_uzs NUMERIC(20, 8) NOT NULL,
    official_diff_uzs NUMERIC(20, 8) NOT NULL,
    rate_uzs NUMERIC(20, 8) NOT NULL,
    reported_change_uzs NUMERIC(20, 8) NOT NULL,

    PRIMARY KEY (currency, rate_date),

    CHECK (currency IN ('USD', 'EUR', 'RUB')),
    CHECK (nominal > 0),
    CHECK (official_rate_uzs > 0),
    CHECK (rate_uzs > 0)
);

CREATE INDEX IF NOT EXISTS idx_exchange_rates_date
ON analytics.exchange_rates(rate_date);
