"""
ETL Configuration Module
Centralizes database connections and settings.
"""
import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables
load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent.parent
STAGING_DIR = BASE_DIR / 'staging'
LOGS_DIR = BASE_DIR / 'logs'
QUALITY_DIR = BASE_DIR / 'quality-reports'
DW_DIR = BASE_DIR.parent / '04-Data-Warehouse'

# Ensure directories exist
STAGING_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
QUALITY_DIR.mkdir(exist_ok=True)

# MongoDB connection
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/direction')
MONGODB_DB = 'direction'

def get_mongo_client():
    """Returns a connected MongoDB client."""
    return MongoClient(MONGODB_URI)

def get_mongo_db():
    """Returns the MongoDB database object."""
    client = get_mongo_client()
    return client[MONGODB_DB]

# SQLite connection
DW_PATH = os.getenv('DW_PATH', str(DW_DIR / 'direction_dw.db'))

def get_sqlite_connection():
    """Returns a SQLite connection to the data warehouse."""
    conn = sqlite3.connect(DW_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# Date range for DimDate generation
DATE_RANGE_START = '2024-01-01'
DATE_RANGE_END = '2025-12-31'

# Logging configuration
import logging
from datetime import datetime

LOG_FILE = LOGS_DIR / f"etl_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('ETL')
