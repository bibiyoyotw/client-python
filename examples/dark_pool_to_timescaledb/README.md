# Dark Pool Data Downloader → TimescaleDB

Downloads **short-volume / dark-pool data** for a configurable list of stock
tickers from the [Massive](https://massive.com/) (formerly Polygon.io) API
and upserts every record into a **TimescaleDB** hypertable.

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | ≥ 3.9 |
| TimescaleDB | ≥ 2.x (PostgreSQL ≥ 14 recommended) |

---

## Install Dependencies

```bash
pip install massive psycopg2-binary
```

---

## Configuration

Edit **`config.py`** before running:

```python
# Tickers to download
TICKERS_LIST = ["AAPL", "NVDA", "MSFT", ...]

# Date range
START_DATE = datetime.date(2026, 1, 1)
END_DATE   = datetime.date.today()   # change to a fixed date if needed

# TimescaleDB connection
DB_HOST     = "localhost"
DB_PORT     = 5432
DB_NAME     = "market_data"
DB_USER     = "postgres"
DB_PASSWORD = "postgres"

# Concurrency
MAX_WORKERS = 10
```

---

## Set API Key

```bash
export MASSIVE_API_KEY="your_api_key_here"
```

Or set `MASSIVE_API_KEY = "your_key"` directly in `config.py`.

---

## Run

```bash
# Download all tickers defined in config.py
python main.py

# Override tickers from the command line
python main.py AAPL NVDA MSFT
```

---

## TimescaleDB Schema

The script creates the following hypertable automatically on first run:

```sql
CREATE TABLE dark_pool_data (
    time                                TIMESTAMPTZ  NOT NULL,
    ticker                              TEXT         NOT NULL,
    short_volume                        BIGINT,
    short_volume_ratio                  DOUBLE PRECISION,
    total_volume                        BIGINT,
    exempt_volume                       BIGINT,
    non_exempt_volume                   BIGINT,
    adf_short_volume                    BIGINT,
    adf_short_volume_exempt             BIGINT,
    nasdaq_carteret_short_volume        BIGINT,
    nasdaq_carteret_short_volume_exempt BIGINT,
    nasdaq_chicago_short_volume         BIGINT,
    nasdaq_chicago_short_volume_exempt  BIGINT,
    nyse_short_volume                   BIGINT,
    nyse_short_volume_exempt            BIGINT,
    PRIMARY KEY (time, ticker)
);
```

> Re-running the script is **safe** — existing rows are updated (upserted),
> not duplicated.

---

## Data Source

The Massive API's **`/stocks/v1/short-volume`** endpoint provides daily
short-volume statistics broken down by reporting venue (ADF, NASDAQ
Carteret/Chicago, NYSE). This is the standard dark-pool data proxy
accessible through the official client.

API docs: <https://massive.com/docs/rest/stocks/fundamentals/short-volume>
