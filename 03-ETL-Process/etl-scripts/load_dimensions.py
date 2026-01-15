"""
Load Dimensions - Load all dimension tables into SQLite
Implements truncate-and-load strategy for dimension tables.
"""
import pandas as pd
import sqlite3
from config import STAGING_DIR, DW_PATH, logger


def create_tables_if_not_exist(conn):
    """Create dimension and fact tables if they don't exist."""
    logger.info("Ensuring database schema exists...")
    
    # Read and execute DDL scripts
    ddl_statements = """
    -- DimPriority
    CREATE TABLE IF NOT EXISTS DimPriority (
        priority_key INTEGER PRIMARY KEY,
        priority_name TEXT NOT NULL,
        priority_order INTEGER NOT NULL
    );
    
    -- DimDate
    CREATE TABLE IF NOT EXISTS DimDate (
        date_key INTEGER PRIMARY KEY,
        full_date TEXT NOT NULL,
        day INTEGER NOT NULL,
        month INTEGER NOT NULL,
        month_name TEXT NOT NULL,
        quarter INTEGER NOT NULL,
        year INTEGER NOT NULL,
        day_of_week INTEGER NOT NULL,
        day_name TEXT NOT NULL,
        is_weekend INTEGER NOT NULL,
        week_of_year INTEGER NOT NULL
    );
    
    -- DimUser
    CREATE TABLE IF NOT EXISTS DimUser (
        user_key INTEGER PRIMARY KEY,
        source_user_id TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        registration_date TEXT,
        gamification_level INTEGER DEFAULT 1,
        total_xp INTEGER DEFAULT 0,
        current_streak INTEGER DEFAULT 0,
        longest_streak INTEGER DEFAULT 0
    );
    
    -- DimTrack
    CREATE TABLE IF NOT EXISTS DimTrack (
        track_key INTEGER PRIMARY KEY,
        source_track_id TEXT NOT NULL UNIQUE,
        track_name TEXT NOT NULL,
        status TEXT NOT NULL,
        current_level INTEGER NOT NULL,
        target_level INTEGER NOT NULL,
        progress_percentage REAL NOT NULL
    );
    
    -- FactTaskActivity
    CREATE TABLE IF NOT EXISTS FactTaskActivity (
        task_key INTEGER PRIMARY KEY,
        date_key INTEGER NOT NULL,
        completion_date_key INTEGER,
        user_key INTEGER NOT NULL,
        track_key INTEGER NOT NULL DEFAULT 0,
        priority_key INTEGER NOT NULL,
        source_task_id TEXT NOT NULL UNIQUE,
        is_completed INTEGER NOT NULL DEFAULT 0,
        time_to_complete_hours REAL,
        FOREIGN KEY (date_key) REFERENCES DimDate(date_key),
        FOREIGN KEY (completion_date_key) REFERENCES DimDate(date_key),
        FOREIGN KEY (user_key) REFERENCES DimUser(user_key),
        FOREIGN KEY (track_key) REFERENCES DimTrack(track_key),
        FOREIGN KEY (priority_key) REFERENCES DimPriority(priority_key)
    );
    """
    
    cursor = conn.cursor()
    cursor.executescript(ddl_statements)
    conn.commit()
    logger.info("Database schema verified")


def load_dim_priority(conn):
    """Load static priority dimension."""
    logger.info("Loading DimPriority...")
    
    cursor = conn.cursor()
    
    # Truncate
    cursor.execute("DELETE FROM DimPriority")
    
    # Insert static data
    priorities = [
        (1, 'low', 1),
        (2, 'medium', 2),
        (3, 'high', 3)
    ]
    cursor.executemany(
        "INSERT INTO DimPriority (priority_key, priority_name, priority_order) VALUES (?, ?, ?)",
        priorities
    )
    
    conn.commit()
    logger.info(f"Loaded {len(priorities)} priority records")
    return len(priorities)


def load_dim_date(conn):
    """Load date dimension from staging CSV."""
    logger.info("Loading DimDate...")
    
    df = pd.read_csv(STAGING_DIR / 'dim_date.csv')
    
    cursor = conn.cursor()
    
    # Truncate
    cursor.execute("DELETE FROM DimDate")
    
    # Insert all records
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO DimDate (
                date_key, full_date, day, month, month_name, 
                quarter, year, day_of_week, day_name, is_weekend, week_of_year
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row['date_key']), row['full_date'], int(row['day']), int(row['month']),
            row['month_name'], int(row['quarter']), int(row['year']), int(row['day_of_week']),
            row['day_name'], int(row['is_weekend']), int(row['week_of_year'])
        ))
    
    conn.commit()
    logger.info(f"Loaded {len(df)} date records")
    return len(df)


def load_dim_user(conn):
    """Load user dimension from staging CSV."""
    logger.info("Loading DimUser...")
    
    df = pd.read_csv(STAGING_DIR / 'dim_user.csv')
    
    cursor = conn.cursor()
    
    # Truncate
    cursor.execute("DELETE FROM DimUser")
    
    # Insert all records
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO DimUser (
                user_key, source_user_id, name, email, registration_date,
                gamification_level, total_xp, current_streak, longest_streak
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row['user_key']), row['source_user_id'], row['name'], row['email'],
            row['registration_date'], int(row['gamification_level']), int(row['total_xp']),
            int(row['current_streak']), int(row['longest_streak'])
        ))
    
    conn.commit()
    logger.info(f"Loaded {len(df)} user records")
    return len(df)


def load_dim_track(conn):
    """Load track dimension from staging CSV."""
    logger.info("Loading DimTrack...")
    
    df = pd.read_csv(STAGING_DIR / 'dim_track.csv')
    
    cursor = conn.cursor()
    
    # Truncate
    cursor.execute("DELETE FROM DimTrack")
    
    # Insert "No Track" row (track_key = 0)
    cursor.execute("""
        INSERT INTO DimTrack (
            track_key, source_track_id, track_name, status, 
            current_level, target_level, progress_percentage
        ) VALUES (0, 'NO_TRACK', 'No Track Assigned', 'N/A', 0, 0, 0.0)
    """)
    
    # Insert all records from staging
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO DimTrack (
                track_key, source_track_id, track_name, status,
                current_level, target_level, progress_percentage
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row['track_key']), row['source_track_id'], row['track_name'],
            row['status'], int(row['current_level']), int(row['target_level']),
            float(row['progress_percentage'])
        ))
    
    conn.commit()
    logger.info(f"Loaded {len(df) + 1} track records (including 'No Track')")
    return len(df) + 1


def load_all_dimensions():
    """Load all dimension tables."""
    logger.info("=" * 60)
    logger.info("LOADING DIMENSION TABLES")
    logger.info("=" * 60)
    
    conn = sqlite3.connect(DW_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")  # Disable during load
    
    results = {}
    
    try:
        # Create schema if needed
        create_tables_if_not_exist(conn)
        
        # Load dimensions in order
        results['DimPriority'] = load_dim_priority(conn)
        results['DimDate'] = load_dim_date(conn)
        results['DimUser'] = load_dim_user(conn)
        results['DimTrack'] = load_dim_track(conn)
        
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error loading dimensions: {e}")
        raise
    finally:
        conn.close()
    
    logger.info("=" * 60)
    logger.info("DIMENSION LOADING COMPLETE")
    logger.info("=" * 60)
    for table, count in results.items():
        logger.info(f"  {table}: {count} records")
    
    return results


if __name__ == '__main__':
    load_all_dimensions()
