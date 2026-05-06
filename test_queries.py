import duckdb

PARQUET_FILE = "data/yellow_tripdata_2026-01.parquet"

con = duckdb.connect()

# Summary over date range
con.execute(f"""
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
FROM read_parquet('{PARQUET_FILE}')
WHERE tpep_pickup_datetime IS NOT NULL
  AND tpep_dropoff_datetime IS NOT NULL
  AND trip_distance IS NOT NULL
  AND trip_distance > 0
  AND PULocationID IS NOT NULL
  AND DOLocationID IS NOT NULL
""")

start_date = "2026-01-01"
end_date = "2026-02-01"

summary_df = con.execute("""
    SELECT
        COUNT(*) AS trip_count,
        ROUND(SUM(trip_distance), 2) AS total_distance,
        ROUND(AVG(trip_distance), 2) AS avg_distance,
        ROUND(AVG(total_amount), 2) AS avg_total_amount
    FROM taxi_clean
    WHERE tpep_pickup_datetime >= ?
      AND tpep_pickup_datetime < ?
""", [start_date, end_date]).df()

print("Summary result:")
print(summary_df)

# Aggregation by pickup hour
hourly_df = con.execute("""
    SELECT
        EXTRACT('hour' FROM tpep_pickup_datetime) AS pickup_hour,
        COUNT(*) AS trip_count,
        ROUND(SUM(trip_distance), 2) AS total_distance,
        ROUND(AVG(total_amount), 2) AS avg_total_amount
    FROM taxi_clean
    WHERE tpep_pickup_datetime >= ?
      AND tpep_pickup_datetime < ?
    GROUP BY 1
    ORDER BY 1
""", [start_date, end_date]).df()

print("\nHourly result:")
print(hourly_df)

# Top pickup zones
zones_df = con.execute("""
    SELECT
        PULocationID,
        COUNT(*) AS trip_count,
        ROUND(SUM(trip_distance), 2) AS total_distance,
        ROUND(AVG(total_amount), 2) AS avg_total_amount
    FROM taxi_clean
    WHERE tpep_pickup_datetime >= ?
      AND tpep_pickup_datetime < ?
    GROUP BY 1
    ORDER BY trip_count DESC
    LIMIT 10
""", [start_date, end_date]).df()

print("\nTop pickup zones:")
print(zones_df)
