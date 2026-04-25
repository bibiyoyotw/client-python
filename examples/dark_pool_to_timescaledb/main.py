"""
Dark-pool data downloader → TimescaleDB.

Uses the official Massive (formerly Polygon.io) Python client to fetch
short-volume data (the standard dark-pool proxy available via the API) for
a configurable list of tickers and date range, then upserts every record
into a TimescaleDB hypertable.

Usage
-----
1. Install dependencies:
       pip install massive psycopg2-binary

2. Set your Massive API key:
       export MASSIVE_API_KEY="your_api_key_here"

3. Edit config.py to adjust tickers, date range, and DB settings.

4. Run:
       python main.py

The script is idempotent — re-running it will upsert (overwrite) existing
rows rather than creating duplicates.
"""

import datetime
import logging
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional, Tuple

import config
import db
from massive import RESTClient

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Download helper
# ---------------------------------------------------------------------------

Row = Tuple  # matches db._UPSERT_SQL column order


def _fetch_short_volume(
    ticker: str,
    date_gte: str,
    date_lte: str,
) -> List[Row]:
    """
    Fetch all short-volume (dark-pool) records for *ticker* within
    [date_gte, date_lte] from the Massive API.

    Returns a list of row tuples ready for db.upsert_rows().
    """
    client = RESTClient(
        api_key=config.MASSIVE_API_KEY,
        read_timeout=30.0,
    )

    rows: List[Row] = []
    try:
        for item in client.list_short_volume(
            ticker=ticker,
            date_gte=date_gte,
            date_lte=date_lte,
            limit=config.API_LIMIT,
            sort="date",
            order="asc",
        ):
            if item.date is None:
                continue
            # Parse the date string (YYYY-MM-DD) into a timezone-aware timestamp
            ts = datetime.datetime.fromisoformat(item.date).replace(
                tzinfo=datetime.timezone.utc
            )
            rows.append((
                ts,
                item.ticker or ticker,
                item.short_volume,
                item.short_volume_ratio,
                item.total_volume,
                item.exempt_volume,
                item.non_exempt_volume,
                item.adf_short_volume,
                item.adf_short_volume_exempt,
                item.nasdaq_carteret_short_volume,
                item.nasdaq_carteret_short_volume_exempt,
                item.nasdaq_chicago_short_volume,
                item.nasdaq_chicago_short_volume_exempt,
                item.nyse_short_volume,
                item.nyse_short_volume_exempt,
            ))
    except Exception as exc:
        logger.warning("Failed to fetch %s: %s", ticker, exc)

    return rows


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def download_and_store(
    tickers: List[str],
    start_date: datetime.date,
    end_date: datetime.date,
    max_workers: Optional[int] = None,
) -> None:
    """
    Download dark-pool data for all *tickers* between *start_date* and
    *end_date*, then upsert into TimescaleDB.
    """
    date_gte = start_date.isoformat()
    date_lte = end_date.isoformat()
    workers = max_workers or config.MAX_WORKERS

    logger.info(
        "Starting download: %d tickers, %s → %s, workers=%d",
        len(tickers), date_gte, date_lte, workers,
    )

    # Set up DB schema once
    conn = db.get_connection()
    db.setup_schema(conn)
    conn.close()

    total_rows = 0
    completed = 0

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(_fetch_short_volume, ticker, date_gte, date_lte): ticker
            for ticker in tickers
        }

        for future in as_completed(futures):
            ticker = futures[future]
            completed += 1
            try:
                rows = future.result()
            except Exception as exc:
                logger.error("[%d/%d] %s — unexpected error: %s",
                             completed, len(tickers), ticker, exc)
                continue

            if rows:
                try:
                    write_conn = db.get_connection()
                    n = db.upsert_rows(write_conn, rows)
                    write_conn.close()
                    total_rows += n
                    logger.info(
                        "[%d/%d] %-6s → %d rows upserted.",
                        completed, len(tickers), ticker, n,
                    )
                except Exception as exc:
                    logger.error("[%d/%d] %s — DB write failed: %s",
                                 completed, len(tickers), ticker, exc)
            else:
                logger.info(
                    "[%d/%d] %-6s → no data returned.",
                    completed, len(tickers), ticker,
                )

    logger.info("Done. Total rows upserted: %d", total_rows)


if __name__ == "__main__":
    # Allow overriding tickers from the command line:
    #   python main.py AAPL NVDA MSFT
    cli_tickers = sys.argv[1:]
    tickers = cli_tickers if cli_tickers else config.TICKERS_LIST

    download_and_store(
        tickers=tickers,
        start_date=config.START_DATE,
        end_date=config.END_DATE,
    )
