"""
Transform FactTaskActivity - Main Fact Table
Transforms task data with dimension key lookups and calculated metrics.
"""
import pandas as pd
from datetime import datetime
from config import STAGING_DIR, logger


def to_date_key(date_str):
    """Convert date string to YYYYMMDD integer key."""
    if pd.isna(date_str) or date_str == '' or date_str == 'None':
        return None
    try:
        # Handle various date formats
        if isinstance(date_str, str):
            # Try ISO format first
            dt = pd.to_datetime(date_str)
            return int(dt.strftime('%Y%m%d'))
        return None
    except Exception:
        return None


def calculate_hours_between(start_str, end_str):
    """Calculate hours between two datetime strings."""
    if pd.isna(start_str) or pd.isna(end_str):
        return None
    try:
        start = pd.to_datetime(start_str)
        end = pd.to_datetime(end_str)
        delta = end - start
        hours = delta.total_seconds() / 3600
        return round(hours, 2) if hours >= 0 else None
    except Exception:
        return None


def transform_fact_task_activity():
    """Transform tasks into FactTaskActivity fact table."""
    logger.info("Starting transformation: FactTaskActivity")
    
    # Load staging data
    tasks_path = STAGING_DIR / 'tasks_raw.csv'
    dim_user_path = STAGING_DIR / 'dim_user.csv'
    dim_track_path = STAGING_DIR / 'dim_track.csv'
    
    tasks_df = pd.read_csv(tasks_path)
    dim_user_df = pd.read_csv(dim_user_path)
    dim_track_df = pd.read_csv(dim_track_path)
    
    logger.info(f"Loaded {len(tasks_df)} tasks for transformation")
    
    # === DATA CLEANING ===
    
    # Remove duplicates
    tasks_df = tasks_df.drop_duplicates(subset=['_id'])
    
    # Handle missing priority
    tasks_df['priority'] = tasks_df['priority'].fillna('medium')
    tasks_df['priority'] = tasks_df['priority'].str.strip().str.lower()
    
    # Standardize priority values
    valid_priorities = ['low', 'medium', 'high']
    tasks_df.loc[~tasks_df['priority'].isin(valid_priorities), 'priority'] = 'medium'
    
    # Handle completed flag
    tasks_df['completed'] = tasks_df['completed'].fillna(False)
    # Convert various representations to boolean
    tasks_df['completed'] = tasks_df['completed'].apply(
        lambda x: 1 if str(x).lower() in ['true', '1', 'yes'] else 0
    )
    
    # === DIMENSION KEY LOOKUPS ===
    
    # Create user key mapping
    user_key_map = dict(zip(dim_user_df['source_user_id'], dim_user_df['user_key']))
    
    # Create track key mapping (0 = No Track)
    track_key_map = dict(zip(dim_track_df['source_track_id'], dim_track_df['track_key']))
    
    # Create priority key mapping
    priority_key_map = {'low': 1, 'medium': 2, 'high': 3}
    
    # === BUILD FACT TABLE ===
    
    fact_records = []
    skipped = 0
    
    for _, row in tasks_df.iterrows():
        # Lookup user key
        user_key = user_key_map.get(row['userId'])
        if user_key is None:
            skipped += 1
            continue  # Skip if user not found
        
        # Lookup track key (default to 0 for no track)
        track_id = row.get('trackId')
        if pd.isna(track_id) or track_id == '' or track_id == 'None':
            track_key = 0
        else:
            track_key = track_key_map.get(track_id, 0)
        
        # Get priority key
        priority_key = priority_key_map.get(row['priority'], 2)
        
        # Calculate date keys
        date_key = to_date_key(row['createdAt'])
        completion_date_key = to_date_key(row['updatedAt']) if row['completed'] == 1 else None
        
        # Calculate time to complete
        time_to_complete = None
        if row['completed'] == 1:
            time_to_complete = calculate_hours_between(row['createdAt'], row['updatedAt'])
        
        fact_records.append({
            'date_key': date_key,
            'completion_date_key': completion_date_key,
            'user_key': user_key,
            'track_key': track_key,
            'priority_key': priority_key,
            'source_task_id': row['_id'],
            'is_completed': row['completed'],
            'time_to_complete_hours': time_to_complete
        })
    
    fact_df = pd.DataFrame(fact_records)
    
    # Add surrogate key
    fact_df.insert(0, 'task_key', range(1, len(fact_df) + 1))
    
    # === DATA QUALITY CHECKS ===
    
    # Remove records with null date_key
    null_dates = fact_df['date_key'].isna().sum()
    if null_dates > 0:
        logger.warning(f"Removing {null_dates} records with null date_key")
        fact_df = fact_df.dropna(subset=['date_key'])
    
    # Reassign task_key after filtering
    fact_df['task_key'] = range(1, len(fact_df) + 1)
    
    # Save to staging
    output_path = STAGING_DIR / 'fact_task_activity.csv'
    fact_df.to_csv(output_path, index=False)
    
    logger.info(f"Transformed {len(fact_df)} fact records (skipped {skipped} orphan records)")
    
    # Log summary stats
    completed = fact_df['is_completed'].sum()
    completion_rate = (completed / len(fact_df) * 100) if len(fact_df) > 0 else 0
    logger.info(f"Completion rate: {completion_rate:.1f}% ({completed}/{len(fact_df)})")
    
    return fact_df


if __name__ == '__main__':
    transform_fact_task_activity()
