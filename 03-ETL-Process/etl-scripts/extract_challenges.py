"""
Extract Challenges from MongoDB
Exports challenge data to staging CSV file.
"""
import pandas as pd
from config import get_mongo_db, STAGING_DIR, logger


def extract_challenges():
    """Extract challenges collection from MongoDB."""
    logger.info("Starting extraction: challenges")
    
    db = get_mongo_db()
    
    # Query all challenges
    cursor = db.challenges.find({})
    challenges_list = list(cursor)
    
    if not challenges_list:
        logger.warning("No challenges found in MongoDB")
        return pd.DataFrame()
    
    # Convert to DataFrame
    df = pd.DataFrame(challenges_list)
    
    # Select relevant columns
    columns_to_keep = [
        '_id', 'userId', 'title', 'difficulty', 'category',
        'status', 'isTimed', 'durationMinutes',
        'startedAt', 'completedAt', 'xpAwarded', 'createdAt'
    ]
    df = df[[col for col in columns_to_keep if col in df.columns]]
    
    # Convert ObjectId fields to string
    df['_id'] = df['_id'].astype(str)
    df['userId'] = df['userId'].astype(str)
    
    # Save to staging
    output_path = STAGING_DIR / 'challenges_raw.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Extracted {len(df)} challenges to {output_path}")
    return df


if __name__ == '__main__':
    extract_challenges()
