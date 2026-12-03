"""Cleans the raw OWID CO2 CSV data and loads the cleaned file into SQLite"""

import logging
import sqlite3
from pathlib import Path

from cleaning import load_data, clean

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
    datefmt="%H:%M:%S",
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "owid-co2-data.csv"
DB_PATH = PROJECT_ROOT / "data" / "emissions.db"
TABLE_NAME = "emissions"

def save_to_sqlite(df, db_path=DB_PATH, table=TABLE_NAME):
    """replace table with cleaned data and index common lookups"""
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table, conn, if_exists="replace", index=False)
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_country_year ON {table} (country, year)")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_year ON {table} (year)")
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    logger.info(f"Saved {count} rows to {db_path.name}, table '{table}'")


def main():
    raw = load_data(RAW_PATH)
    cleaned = clean(raw)
    save_to_sqlite(cleaned)


if __name__ == "__main__":
    main()
