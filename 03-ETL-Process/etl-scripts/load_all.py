"""
Load All - Master Loading Script
Loads all dimensions first, then facts, into the SQLite data warehouse.
"""
import sqlite3
from datetime import datetime
from config import logger, DW_PATH

from load_dimensions import load_all_dimensions
from load_facts import load_all_facts


def verify_data_warehouse():
    """Verify data warehouse integrity after loading."""
    logger.info("Verifying data warehouse...")
    
    conn = sqlite3.connect(DW_PATH)
    cursor = conn.cursor()
    
    # Count records in each table
    tables = ['DimPriority', 'DimDate', 'DimUser', 'DimTrack', 'FactTaskActivity']
    counts = {}
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        counts[table] = cursor.fetchone()[0]
    
    # Verify foreign key integrity
    cursor.execute("""
        SELECT COUNT(*) FROM FactTaskActivity f
        LEFT JOIN DimUser u ON f.user_key = u.user_key
        WHERE u.user_key IS NULL
    """)
    orphan_users = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT COUNT(*) FROM FactTaskActivity f
        LEFT JOIN DimTrack t ON f.track_key = t.track_key
        WHERE t.track_key IS NULL
    """)
    orphan_tracks = cursor.fetchone()[0]
    
    conn.close()
    
    logger.info("Data Warehouse Verification:")
    for table, count in counts.items():
        logger.info(f"  {table}: {count} records")
    
    if orphan_users > 0:
        logger.warning(f"  Orphan user references: {orphan_users}")
    if orphan_tracks > 0:
        logger.warning(f"  Orphan track references: {orphan_tracks}")
    
    return counts


def run_all_loads():
    """Execute complete loading phase."""
    logger.info("=" * 60)
    logger.info("STARTING LOADING PHASE")
    logger.info(f"Target: {DW_PATH}")
    logger.info("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # Load dimensions first (facts depend on them)
        dim_results = load_all_dimensions()
        
        # Then load facts
        fact_results = load_all_facts()
        
        # Verify integrity
        verify_data_warehouse()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("=" * 60)
        logger.info("LOADING PHASE COMPLETE")
        logger.info(f"Duration: {duration:.1f} seconds")
        logger.info("=" * 60)
        
        return {**dim_results, **fact_results}
        
    except Exception as e:
        logger.error(f"Loading phase failed: {e}")
        raise


if __name__ == '__main__':
    run_all_loads()
