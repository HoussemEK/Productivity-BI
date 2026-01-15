"""
Extract Tracks from MongoDB
Exports track/goal data to staging CSV file.
"""
import pandas as pd
from config import get_mongo_db, STAGING_DIR, logger


def extract_tracks():
    """Extract tracks collection from MongoDB."""
    logger.info("Starting extraction: tracks")
    
    db = get_mongo_db()
    
    # Query all tracks
    cursor = db.tracks.find({})
    tracks_list = list(cursor)
    
    if not tracks_list:
        logger.warning("No tracks found in MongoDB")
        return pd.DataFrame()
    
    # Convert to DataFrame
    df = pd.DataFrame(tracks_list)
    
    # Select relevant columns
    columns_to_keep = [
        '_id', 'userId', 'name', 'status',
        'currentLevel', 'targetLevel', 'createdAt', 'completedAt'
    ]
    df = df[[col for col in columns_to_keep if col in df.columns]]
    
    # Convert ObjectId fields to string
    df['_id'] = df['_id'].astype(str)
    df['userId'] = df['userId'].astype(str)
    
    # Save to staging
    output_path = STAGING_DIR / 'tracks_raw.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Extracted {len(df)} tracks to {output_path}")
    return df


if __name__ == '__main__':
    extract_tracks()
