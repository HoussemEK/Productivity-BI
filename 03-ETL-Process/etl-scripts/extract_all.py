"""
Extract All - Master Extraction Script
Runs all extraction scripts and produces a summary.
If MongoDB is unavailable, falls back to existing CSV exports.
"""
import shutil
from pathlib import Path
from config import logger, STAGING_DIR, BASE_DIR

from extract_users import extract_users
from extract_tasks import extract_tasks
from extract_tracks import extract_tracks
from extract_gamification import extract_gamification
from extract_challenges import extract_challenges


# Fallback source directory (pre-exported CSVs)
RAW_DATA_DIR = BASE_DIR.parent / '02-Data-Sources' / 'raw-data'


def copy_from_raw_data():
    """Copy pre-exported CSVs to staging as fallback."""
    logger.info("MongoDB unavailable - using pre-exported CSV files from raw-data")
    
    csv_files = {
        'users.csv': 'users_raw.csv',
        'tasks.csv': 'tasks_raw.csv',
        'tracks.csv': 'tracks_raw.csv',
        'gamification.csv': 'gamification_raw.csv',
        'challenges.csv': 'challenges_raw.csv',
    }
    
    results = {}
    for src_name, dst_name in csv_files.items():
        src_path = RAW_DATA_DIR / src_name
        dst_path = STAGING_DIR / dst_name
        if src_path.exists():
            shutil.copy(src_path, dst_path)
            # Count rows (excluding header)
            with open(dst_path, 'r', encoding='utf-8') as f:
                row_count = sum(1 for _ in f) - 1
            results[src_name.replace('.csv', '')] = row_count
            logger.info(f"Copied {src_name} to staging ({row_count} records)")
        else:
            logger.warning(f"Raw data file not found: {src_path}")
            results[src_name.replace('.csv', '')] = 'NOT FOUND'
    
    return results


def run_all_extractions():
    """Execute all extraction scripts and log results."""
    logger.info("=" * 60)
    logger.info("STARTING EXTRACTION PHASE")
    logger.info("=" * 60)
    
    results = {}
    total_records = 0
    
    try:
        # Try MongoDB extraction first
        df = extract_users()
        results['users'] = len(df)
        total_records += len(df)
    except Exception as e:
        logger.error(f"Failed to extract users: {e}")
        results['users'] = 'ERROR'
    
    try:
        df = extract_tasks()
        results['tasks'] = len(df)
        total_records += len(df)
    except Exception as e:
        logger.error(f"Failed to extract tasks: {e}")
        results['tasks'] = 'ERROR'
    
    try:
        df = extract_tracks()
        results['tracks'] = len(df)
        total_records += len(df)
    except Exception as e:
        logger.error(f"Failed to extract tracks: {e}")
        results['tracks'] = 'ERROR'
    
    try:
        df = extract_gamification()
        results['gamification'] = len(df)
        total_records += len(df)
    except Exception as e:
        logger.error(f"Failed to extract gamification: {e}")
        results['gamification'] = 'ERROR'
    
    try:
        df = extract_challenges()
        results['challenges'] = len(df)
        total_records += len(df)
    except Exception as e:
        logger.error(f"Failed to extract challenges: {e}")
        results['challenges'] = 'ERROR'
    
    # If MongoDB returned 0 records, use fallback
    if total_records == 0:
        logger.warning("MongoDB returned 0 records - using fallback")
        results = copy_from_raw_data()
    
    # Summary
    logger.info("=" * 60)
    logger.info("EXTRACTION PHASE COMPLETE")
    logger.info("=" * 60)
    logger.info("Summary:")
    for collection, count in results.items():
        logger.info(f"  {collection}: {count} records")
    logger.info(f"Staging directory: {STAGING_DIR}")
    
    return results


if __name__ == '__main__':
    run_all_extractions()

