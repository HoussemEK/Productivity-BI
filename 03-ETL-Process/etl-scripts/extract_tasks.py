"""
Extract Tasks from MongoDB
Exports task data to staging CSV file.
"""
import pandas as pd
from config import get_mongo_db, STAGING_DIR, logger


def extract_tasks():
    """Extract tasks collection from MongoDB."""
    logger.info("Starting extraction: tasks")
    
    db = get_mongo_db()
    
    # Query all tasks
    cursor = db.tasks.find({})
    tasks_list = list(cursor)
    
    if not tasks_list:
        logger.warning("No tasks found in MongoDB")
        return pd.DataFrame()
    
    # Convert to DataFrame
    df = pd.DataFrame(tasks_list)
    
    # Select relevant columns
    columns_to_keep = [
        '_id', 'userId', 'title', 'completed', 'priority',
        'trackId', 'trackLevel', 'createdAt', 'updatedAt'
    ]
    df = df[[col for col in columns_to_keep if col in df.columns]]
    
    # Convert ObjectId fields to string
    df['_id'] = df['_id'].astype(str)
    df['userId'] = df['userId'].astype(str)
    
    # Handle nullable trackId
    if 'trackId' in df.columns:
        df['trackId'] = df['trackId'].apply(lambda x: str(x) if pd.notna(x) else None)
    
    # Save to staging
    output_path = STAGING_DIR / 'tasks_raw.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Extracted {len(df)} tasks to {output_path}")
    return df


if __name__ == '__main__':
    extract_tasks()
