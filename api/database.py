"""shared sqlite helpers, where every endpoint reads database through these ayo"""

import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "emissions.db"
TABLE_NAME = "emissions"

def get_connection(db_path=DB_PATH):
    """makes connection to where rows are like dictionaries"""
    if not Path(db_path).exists():
        raise FileNotFoundError(
            f"Database not found at {db_path}. Run: python scripts/load_data.py"
        )
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def query(sql, params=(), db_path=DB_PATH):
    """run a select and returns rows as a list of dictionaries"""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    logger.debug(f"query returned {len(rows)} rows")
    return [dict(row) for row in rows]

