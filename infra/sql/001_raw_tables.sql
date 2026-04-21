USE DATABASE DBT_DB;
USE SCHEMA RAW;

-- Yellow taxi trips. Schema is flexible; dbt layer will standardize.
CREATE TABLE IF NOT EXISTS YELLOW_TRIPS (
    VendorID                INTEGER,
    tpep_pickup_datetime    TIMESTAMP_NTZ,
    tpep_dropoff_datetime   TIMESTAMP_NTZ,
    passenger_count         NUMBER(10, 2),
    trip_distance           NUMBER(10, 2),
    RatecodeID              NUMBER(10, 2),
    store_and_fwd_flag      VARCHAR(1),
    PULocationID            INTEGER,
    DOLocationID            INTEGER,
    payment_type            INTEGER,
    fare_amount             NUMBER(10, 2),
    extra                   NUMBER(10, 2),
    mta_tax                 NUMBER(10, 2),
    tip_amount              NUMBER(10, 2),
    tolls_amount            NUMBER(10, 2),
    improvement_surcharge   NUMBER(10, 2),
    total_amount            NUMBER(10, 2),
    congestion_surcharge    NUMBER(10, 2),
    airport_fee             NUMBER(10, 2),
    cbd_congestion_fee      NUMBER(10, 2),     -- added by TLC in 2025
    source_file             VARCHAR,
    loaded_at               TIMESTAMP_NTZ      DEFAULT CURRENT_TIMESTAMP()
);

-- Daily NYC weather
CREATE TABLE IF NOT EXISTS WEATHER_DAILY (
    weather_date            DATE,
    temp_max_c              NUMBER(5, 2),
    temp_min_c              NUMBER(5, 2),
    precipitation_mm        NUMBER(6, 2),
    wind_max_kmh            NUMBER(6, 2),
    loaded_at               TIMESTAMP_NTZ      DEFAULT CURRENT_TIMESTAMP()
);

-- Taxi zones lookup
CREATE TABLE IF NOT EXISTS TAXI_ZONES (
    location_id             INTEGER,
    borough                 VARCHAR,
    zone                    VARCHAR,
    service_zone            VARCHAR,
    loaded_at               TIMESTAMP_NTZ      DEFAULT CURRENT_TIMESTAMP()
);

-- Idempotency tracking: what have we already loaded?
CREATE TABLE IF NOT EXISTS LOAD_AUDIT (
    dataset                 VARCHAR,           -- 'yellow_trips' | 'weather' | 'zones'
    partition_key           VARCHAR,           -- e.g. '2024-01' for trips, date range for weather
    row_count               INTEGER,
    loaded_at               TIMESTAMP_NTZ      DEFAULT CURRENT_TIMESTAMP(),
    status                  VARCHAR            DEFAULT 'SUCCESS',
    PRIMARY KEY (dataset, partition_key)
);