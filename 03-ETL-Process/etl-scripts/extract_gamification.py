"""
Extract Gamification from MongoDB
Exports user XP, levels, and streaks to staging CSV file.
"""
import pandas as pd
from config import get_mongo_db, STAGING_DIR, logger


def extract_gamification():
    """Extract gamifications collection from MongoDB."""
    logger.info("Starting extraction: gamifications")
    
    db = get_mongo_db()
    
    # Query all gamification records
    cursor = db.gamifications.find({})
    gamification_list = list(cursor)
    
    if not gamification_list:
        logger.warning("No gamification records found in MongoDB")
        return pd.DataFrame()
    
    # Convert to DataFrame
    df = pd.DataFrame(gamification_list)
    
    # Select relevant columns
    columns_to_keep = [
        '_id', 'userId', 'xp', 'level',
        'totalTasksCompleted', 'totalChallengesCompleted',
        'currentStreak', 'longestStreak', 'lastActiveDate'
    ]
    df = df[[col for col in columns_to_keep if col in df.columns]]
    
    # Convert ObjectId fields to string
    df['_id'] = df['_id'].astype(str)
    df['userId'] = df['userId'].astype(str)
    
    # Save to staging
    output_path = STAGING_DIR / 'gamification_raw.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Extracted {len(df)} gamification records to {output_path}")
    return df


if __name__ == '__main__':
    extract_gamification()
