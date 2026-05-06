import streamlit as st
import duckdb
import pandas as pd

PARQUET_FILE = "data/yellow_tripdata_2026-01.parquet"

st.set_page_config(page_title="NYC Taxi Dashboard", layout="wide")

@st.cache_resource
def get_connection():
    con = duckdb.connect()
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
    return con

con = get_connection()

st.title("NYC Taxi Mileage & Analytics Dashboard")
st.markdown("**Backend:** DuckDB  |  **Storage format:** Parquet  |  **Focus:** Analytical queries")

st.sidebar.header("Filters")
start_date = st.sidebar.date_input("Start date", value=pd.to_datetime("2026-01-01"))
end_date = st.sidebar.date_input("End date", value=pd.to_datetime("2026-01-31"))

start_str = str(start_date)
end_str = str(pd.to_datetime(end_date) + pd.Timedelta(days=1))[:10]

summary_df = con.execute("""
    SELECT
        COUNT(*) AS trip_count,
        ROUND(SUM(trip_distance), 2) AS total_distance,
        ROUND(AVG(trip_distance), 2) AS avg_distance,
        ROUND(AVG(total_amount), 2) AS avg_total_amount
    FROM taxi_clean
    WHERE tpep_pickup_datetime >= ?
      AND tpep_pickup_datetime < ?
""", [start_str, end_str]).df()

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
""", [start_str, end_str]).df()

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
""", [start_str, end_str]).df()

distance_zones_df = con.execute("""
    SELECT
        PULocationID,
        COUNT(*) AS trip_count,
        ROUND(SUM(trip_distance), 2) AS total_distance,
        ROUND(SUM(total_amount), 2) AS total_revenue
    FROM taxi_clean
    WHERE tpep_pickup_datetime >= ?
      AND tpep_pickup_datetime < ?
    GROUP BY 1
    ORDER BY total_distance DESC
    LIMIT 10
""", [start_str, end_str]).df()

st.subheader("Project Overview")
st.write(
    "This application analyzes NYC taxi trip data using DuckDB directly on Parquet files. "
    "It is designed to show how DuckDB supports analytical workloads through efficient aggregation and column-oriented access."
)

st.subheader("Summary Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Trip Count", f"{int(summary_df.loc[0, 'trip_count']):,}")
col2.metric("Total Distance", f"{summary_df.loc[0, 'total_distance']:,}")
col3.metric("Average Distance", f"{summary_df.loc[0, 'avg_distance']}")
col4.metric("Average Total Amount", f"{summary_df.loc[0, 'avg_total_amount']}")

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Trips by Pickup Hour")
    hourly_chart_df = hourly_df[["pickup_hour", "trip_count"]].set_index("pickup_hour")
    st.bar_chart(hourly_chart_df)

with right_col:
    st.subheader("Top Pickup Zones by Trip Count")
    st.dataframe(zones_df, use_container_width=True)

st.subheader("Top Pickup Zones by Total Distance")
st.dataframe(distance_zones_df, use_container_width=True)

st.subheader("Mapping Application Behavior to DuckDB Internals")
st.markdown("""
**Operation 1: Summary over date range**  
- Application behavior: The user selects a time range and sees overall taxi activity.  
- DuckDB internals: DuckDB directly queries Parquet and reads only the required columns used in aggregation.  
- Why it matters: This reduces unnecessary I/O for analytical workloads.

**Operation 2: Hourly aggregation**  
- Application behavior: The user analyzes how taxi demand changes over the day.  
- DuckDB internals: DuckDB executes grouped aggregation efficiently in vectorized batches.  
- Why it matters: This is faster and more suitable for large analytical scans than row-by-row execution.

**Operation 3: Zone-level analysis**  
- Application behavior: The user identifies the busiest or highest-distance pickup zones.  
- DuckDB internals: DuckDB performs grouping and sorting over millions of rows while scanning only relevant columns.  
- Why it matters: This demonstrates why DuckDB is effective for OLAP-style data exploration.
""")