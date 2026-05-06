-- schema.sql
-- DuckDB setup script for NYC Taxi Mileage & Analytics Dashboard
-- This project uses DuckDB to query a Parquet file directly.
-- Instead of loading the dataset into a permanent table, we define a cleaned analytical view.

CREATE OR REPLACE VIEW taxi_clean AS
SELECT
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    trip_distance,
    PULocationID,
    DOLocationID,
    fare_amount,
    total_amount,
    congestion_surcharge,
    cbd_congestion_fee
FROM read_parquet('data/yellow_tripdata_2026-01.parquet')
WHERE tpep_pickup_datetime IS NOT NULL
  AND tpep_dropoff_datetime IS NOT NULL
  AND trip_distance IS NOT NULL
  AND trip_distance > 0
  AND PULocationID IS NOT NULL
  AND DOLocationID IS NOT NULL;