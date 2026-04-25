"""
Configuration for dark pool data downloader.

Edit this file to change the tickers, date range, and database settings.
"""

import datetime

# ---------------------------------------------------------------------------
# Tickers
# ---------------------------------------------------------------------------
TICKERS_LIST = [
    "DIA", "DXY", "HYG", "IWM", "QQQ", "SMH", "SPY", "TLT", "VIX",
    "AAPL", "ADI", "AEHR", "AEIS", "ALAB", "AMAT", "AMD", "AMKR", "AMZN",
    "ASTS", "ATOM", "AVGO", "AXTI", "BKSY", "CCJ", "CDE", "CLS", "CMAT",
    "COHR", "CRDO", "DOCN", "EOSE", "FN", "FORM", "FSLY", "GLW", "GOOGL",
    "INTC", "IONQ", "KEYS", "KLIC", "LEU", "LITE", "MATA", "MKSI", "MSFT",
    "MTSI", "MU", "NBIS", "NET", "NVDA", "OKLO", "ONTO", "PGY", "POET",
    "QS", "RKLB", "SNDK", "SSRM", "STX", "TE", "TER", "TSEM", "TSM",
    "TTMI", "UCTT", "VICR", "VSH", "WDC", "WOLF", "WULF", "LWLG", "CIEN",
    "VIAV", "Q", "SATL", "CRUS", "UMC", "BE", "PDFS", "POWL", "SMTC",
    "IRDM", "ENTG", "APH", "ARM", "ZS", "RMBS", "NVTS",
]

# ---------------------------------------------------------------------------
# Date range  (YYYY-MM-DD strings or datetime.date objects)
# ---------------------------------------------------------------------------
START_DATE: datetime.date = datetime.date(2026, 1, 1)
END_DATE: datetime.date = datetime.date.today()

# ---------------------------------------------------------------------------
# Massive API
# ---------------------------------------------------------------------------
# Leave as None to read from the MASSIVE_API_KEY environment variable.
MASSIVE_API_KEY = None

# ---------------------------------------------------------------------------
# TimescaleDB connection
# ---------------------------------------------------------------------------
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "market_data"
DB_USER = "postgres"
DB_PASSWORD = "postgres"

# Maximum number of parallel worker threads for downloading
MAX_WORKERS = 10

# Maximum records fetched per API call (Massive allows up to 50 000)
API_LIMIT = 50_000
