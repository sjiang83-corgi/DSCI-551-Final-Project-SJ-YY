# NYC Taxi Mileage and Analytics Dashboard

## Project Overview

This is the final project for DSCI 551: Database Internals + Application Design.

When we started this project, we realized that working with large datasets could be a big problem for data analysis, especially when the application needs to run aggregation queries many times. We looked at traditional database systems such as MySQL and MongoDB. MySQL is good for handling transactions, and MongoDB is useful for flexible document-style data. However, the main workload of our dashboard is analytical scanning, filtering, grouping, and aggregation.

Because of this, we decided to build our NYC Taxi Mileage and Analytics Dashboard with Streamlit, DuckDB, and Parquet files. DuckDB allows us to query the raw Parquet file directly, so we do not need to set up a complicated database server or build a long ETL pipeline before doing the analysis.

The dashboard helps users explore NYC taxi trip data by date range, pickup hour, pickup zone, trip distance, and fare amount.

## Team Members

- Shanglin Jiang
- Yufan Yao

## Database System: DuckDB

We chose DuckDB as our database system.

DuckDB runs directly inside the Python process, which is different from many traditional database systems that use a client-server model. In our project, DuckDB works together with Streamlit. This makes the backend lightweight because we do not need to maintain a separate database server.

We also chose DuckDB because it can read Parquet files directly. The taxi dataset is stored in a columnar format, which fits our analytical workload. DuckDB can read the important columns from the Parquet file and then run SQL queries on them.

The Parquet file for this project should be placed at:

```text
data/yellow_tripdata_2026-01.parquet
```

## Why We Use Parquet

We use Parquet instead of CSV because Parquet is more suitable for analytical queries.

CSV stores data row by row. This means that even if a query only needs a few columns, the system may still need to scan more data. Parquet stores data by column, so DuckDB can read only the columns needed for the current query.

For example, when the dashboard calculates total trip distance and average fare amount, DuckDB mainly needs columns such as:

```text
trip_distance
total_amount
tpep_pickup_datetime
```

It does not need to read every column in the dataset. This is why DuckDB and Parquet work well together for our dashboard.

## Main Application Features

For this project, we used Streamlit to build a Python-based dashboard. The backend uses DuckDB to directly query the Parquet file.

Our dashboard has three main parts.

### 1. Summary Metrics

This gives users a quick overview of taxi activity.

Users can choose a date range from the sidebar. After that, the dashboard calculates:

- total number of trips
- total trip distance
- average trip distance
- average total amount

This feature helps users understand how busy taxi activity is during the selected time period.

### 2. Hourly Aggregation

This feature shows how taxi demand changes throughout the day.

The dashboard groups trips by pickup hour and shows how many trips happen in each hour. This can help users see busy periods, such as rush hours or late-night activity.

### 3. Zone-Level Analysis

This feature helps us find busy taxi pickup areas.

The dashboard groups taxi trips by pickup location ID and shows the most active pickup zones based on trip count and total distance. This helps users understand which pickup zones have more taxi activity during the selected date range.

## Database Setup

The database setup is included in `schema.sql`.

Since DuckDB can read Parquet files directly, our project does not create a traditional permanent table like MySQL. Instead, we create a cleaned view called `taxi_clean`.

The view reads from:

```text
data/yellow_tripdata_2026-01.parquet
```

and filters out invalid rows, including:

- missing pickup datetime
- missing dropoff datetime
- missing trip distance
- trip distance less than or equal to 0
- missing pickup location ID
- missing dropoff location ID

The same setup logic is also included in `app.py` and `test_queries.py`, so the dashboard and the testing script can run by themselves.

## Mapping Application Behavior to DuckDB Internals

One important part of this project is to explain how the application behavior connects with DuckDB internals.

| Application Operation | What the Application Does | What DuckDB Does Internally | Why It Matters |
|---|---|---|---|
| Summary Metrics | The user chooses a date range, and the app calculates trip count, total distance, average distance, and average total amount | DuckDB reads the Parquet file directly and scans the columns needed for aggregation | This reduces unnecessary I/O compared with scanning every field |
| Hourly Aggregation | The app shows taxi activity by pickup hour | DuckDB groups the Parquet data and processes values in batches | This is better for analytical workloads than processing values one by one |
| Zone-Level Analysis | The app finds the busiest pickup zones by trip count or total distance | DuckDB scans relevant columns and then groups and sorts the data | This supports OLAP-style analysis without loading the whole dataset into a separate database server |
| Date Filtering | The user chooses a start date and an end date | DuckDB applies the date conditions when reading the data | This helps reduce the number of records each query needs to process |

## Project Structure

```text
project-folder/
├── app.py
├── test_queries.py
├── schema.sql
├── requirements.txt
├── README.md
└── data/
    └── yellow_tripdata_2026-01.parquet
```

## File Description

| File | Description |
|---|---|
| `app.py` | Main Streamlit dashboard application |
| `test_queries.py` | A separate script for testing the main DuckDB queries |
| `schema.sql` | DuckDB setup script that creates the `taxi_clean` view |
| `requirements.txt` | Python packages needed for the project |
| `README.md` | Project description and running instructions |
| `data/` | Folder for the NYC taxi Parquet dataset |

## Data Requirement

The application expects the dataset file to be placed at: [DSCI551_NYC_Taxi_Project](https://drive.google.com/drive/folders/1f7hCR2Uvys6zmA5kgqiVMJ-_Kv1nri4h?usp=sharing)

```text
data/yellow_tripdata_2026-01.parquet

```text
data/yellow_tripdata_2026-01.parquet
```

If the Parquet file is too large to upload to GitHub, it can be stored in Google Drive. In that case, please download the file from the Google Drive link provided in the final project report and place it inside the `data/` folder.

The file name must stay the same:

```text
yellow_tripdata_2026-01.parquet
```

Otherwise, the code will not be able to find the dataset.

## Installation Instructions

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd <your-repository-folder>
```

### 2. Create a Virtual Environment

For macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

For Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Required Packages

```bash
pip install -r requirements.txt
```

## How to Run the Dashboard

After installing the required packages and moving the Parquet file into the `data/` folder, run:

```bash
streamlit run app.py
```

Then open the local Streamlit URL shown in the terminal.

The dashboard will show:

- project overview
- summary metrics
- trips by pickup hour
- top pickup zones by trip count
- top pickup zones by total distance
- mapping between application behavior and DuckDB internals

## How to Test the Queries

To test the DuckDB queries without opening the Streamlit dashboard, run:

```bash
python test_queries.py
```

This script creates the same `taxi_clean` view and runs the main analytical queries used in the dashboard.

It prints:

- summary result
- hourly result
- top pickup zones

This is useful for checking whether DuckDB can read the Parquet file correctly before starting the full dashboard.

## Requirements

The required Python packages are listed in `requirements.txt`:

```text
streamlit
duckdb
pandas
pyarrow
matplotlib
```

## Comparison with MySQL and MongoDB

MySQL is good for ACID transactions and row-level updates. It is a good choice for web applications and backend services that need frequent inserts and updates.

MongoDB is useful when the data is document-based and the schema needs to be flexible.

However, the main workload of our dashboard is scanning and aggregation. The dashboard needs to filter by date, group by hour or pickup zone, and calculate summary statistics. DuckDB is more suitable for this kind of work because it is designed for analytical queries and can read Parquet files directly.

## Limitations and Lessons Learned

DuckDB worked well for our analytical dashboard, but it also has some limitations.

First, this project uses a static Parquet file. It does not handle real-time data ingestion. If we wanted to build a live taxi monitoring system, we would need a more complex data pipeline.

Second, DuckDB is not designed for high-concurrency transaction management. If many users needed to update records at the same time, an OLTP database such as MySQL would be more appropriate.

Third, DuckDB runs inside the application process, so it shares the memory of the local machine. If the dataset becomes much larger than the available local resources, a distributed system may be a better choice.

The most important lesson from this project is that the database should match the workload. For our BI-style dashboard, DuckDB and Parquet work well together because the application mainly performs read-heavy analytical operations.