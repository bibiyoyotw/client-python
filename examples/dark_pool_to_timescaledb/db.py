"""
TimescaleDB helper: schema setup and bulk upsert.
"""

import logging
from typing import List

import psycopg2
import psycopg2.extras

import config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS dark_pool_data (
    time                                TIMESTAMPTZ     NOT NULL,
    ticker                              TEXT            NOT NULL,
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
"""

_CREATE_HYPERTABLE_SQL = """
SELECT create_hypertable(
    'dark_pool_data', 'time',
    if_not_exists => TRUE,
    migrate_data  => TRUE
);
"""

_UPSERT_SQL = """
INSERT INTO dark_pool_data (
    time,
    ticker,
    short_volume,
    short_volume_ratio,
    total_volume,
    exempt_volume,
    non_exempt_volume,
    adf_short_volume,
    adf_short_volume_exempt,
    nasdaq_carteret_short_volume,
    nasdaq_carteret_short_volume_exempt,
    nasdaq_chicago_short_volume,
    nasdaq_chicago_short_volume_exempt,
    nyse_short_volume,
    nyse_short_volume_exempt
) VALUES %s
ON CONFLICT (time, ticker) DO UPDATE SET
    short_volume                        = EXCLUDED.short_volume,
    short_volume_ratio                  = EXCLUDED.short_volume_ratio,
    total_volume                        = EXCLUDED.total_volume,
    exempt_volume                       = EXCLUDED.exempt_volume,
    non_exempt_volume                   = EXCLUDED.non_exempt_volume,
    adf_short_volume                    = EXCLUDED.adf_short_volume,
    adf_short_volume_exempt             = EXCLUDED.adf_short_volume_exempt,
    nasdaq_carteret_short_volume        = EXCLUDED.nasdaq_carteret_short_volume,
    nasdaq_carteret_short_volume_exempt = EXCLUDED.nasdaq_carteret_short_volume_exempt,
    nasdaq_chicago_short_volume         = EXCLUDED.nasdaq_chicago_short_volume,
    nasdaq_chicago_short_volume_exempt  = EXCLUDED.nasdaq_chicago_short_volume_exempt,
    nyse_short_volume                   = EXCLUDED.nyse_short_volume,
    nyse_short_volume_exempt            = EXCLUDED.nyse_short_volume_exempt;
"""


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def get_connection():
    """Return a new psycopg2 connection from config settings."""
    return psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
    )


def setup_schema(conn) -> None:
    """Create the table and register it as a TimescaleDB hypertable."""
    with conn.cursor() as cur:
        cur.execute(_CREATE_TABLE_SQL)
        cur.execute(_CREATE_HYPERTABLE_SQL)
    conn.commit()
    logger.info("Schema ready (dark_pool_data hypertable).")


def upsert_rows(conn, rows: List[tuple]) -> int:
    """
    Bulk-upsert a list of row tuples into dark_pool_data.

    Each tuple must match the column order in _UPSERT_SQL:
        (time, ticker, short_volume, short_volume_ratio, total_volume,
         exempt_volume, non_exempt_volume, adf_short_volume,
         adf_short_volume_exempt, nasdaq_carteret_short_volume,
         nasdaq_carteret_short_volume_exempt, nasdaq_chicago_short_volume,
         nasdaq_chicago_short_volume_exempt, nyse_short_volume,
         nyse_short_volume_exempt)

    Returns the number of rows processed.
    """
    if not rows:
        return 0
    with conn.cursor() as cur:
        psycopg2.extras.execute_values(cur, _UPSERT_SQL, rows)
    conn.commit()
    return len(rows)
