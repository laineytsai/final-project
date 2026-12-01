"""Cleans the raw OWID CO2 CSV data and loads the cleaned file into SQLite"""

import logging
import sqlite3
from pathlib import Path

from cleaning import load_data
