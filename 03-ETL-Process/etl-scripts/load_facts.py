"""
Load Facts - Load fact table into SQLite
Implements truncate-and-load strategy for the fact table.
"""
import pandas as pd
import sqlite3
from config import STAGING_DIR, DW_PATH, logger


def load_fact_task_activity(conn):
    """Load FactTaskActivity from staging CSV."""
    logger.info("Loading FactTaskActivity...")
    
    df = pd.read_csv(STAGING_DIR / 'fact_task_activity.csv')
    
    cursor = conn.cursor()
    
    # Truncate
    cursor.execute("DELETE FROM FactTaskActivity")
    
    # Insert all records
    loaded = 0
    errors = 0
    
    for _, row in df.iterrows():
        try:
            # Handle nullable completion_date_key
            completion_date_key = None
            if pd.notna(row['completion_date_key']):
                completion_date_key = int(row['completion_date_key'])
            
            # Handle nullable time_to_complete_hours
            time_to_complete = None
            if pd.notna(row['time_to_complete_hours']):
                time_to_complete = float(row['time_to_complete_hours'])
            
            cursor.execute("""
                INSERT INTO FactTaskActivity (
                    task_key, date_key, completion_date_key, user_key, track_key,
                    priority_key, source_task_id, is_completed, time_to_complete_hours
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                int(row['task_key']),
                int(row['date_key']),
                completion_date_key,
                int(row['user_key']),
                int(row['track_key']),
                int(row['priority_key']),
                row['source_task_id'],
                int(row['is_completed']),
                time_to_complete
            ))
            loaded += 1
            
        except Exception as e:
            errors += 1
            if errors <= 5:  # Log first 5 errors only
                logger.warning(f"Error loading row: {e}")
    
    conn.commit()
    logger.info(f"Loaded {loaded} fact records ({errors} errors)")
    return loaded


def load_all_facts():
    """Load all fact tables."""
    logger.info("=" * 60)
    logger.info("LOADING FACT TABLES")
    logger.info("=" * 60)
    
    conn = sqlite3.connect(DW_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")  # Disable during load for performance
    
    results = {}
    
    try:
        results['FactTaskActivity'] = load_fact_task_activity(conn)
        
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error loading facts: {e}")
        raise
    finally:
        conn.close()
    
    logger.info("=" * 60)
    logger.info("FACT LOADING COMPLETE")
    logger.info("=" * 60)
    for table, count in results.items():
        logger.info(f"  {table}: {count} records")
    
    return results


if __name__ == '__main__':
    load_all_facts()
