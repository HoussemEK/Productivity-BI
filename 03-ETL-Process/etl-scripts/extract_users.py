"""
Extract Users from MongoDB
Exports user data to staging CSV file.
"""
import pandas as pd
from config import get_mongo_db, STAGING_DIR, logger


def extract_users():
    """Extract users collection from MongoDB."""
    logger.info("Starting extraction: users")
    
    db = get_mongo_db()
    
    # Query all users
    cursor = db.users.find({})
    users_list = list(cursor)
    
    if not users_list:
        logger.warning("No users found in MongoDB")
        return pd.DataFrame()
    
    # Convert to DataFrame
    df = pd.DataFrame(users_list)
    
    # Select and rename relevant columns
    columns_to_keep = ['_id', 'name', 'email', 'createdAt', 'updatedAt']
    df = df[[col for col in columns_to_keep if col in df.columns]]
    
    # Convert ObjectId to string
    df['_id'] = df['_id'].astype(str)
    
    # Save to staging
    output_path = STAGING_DIR / 'users_raw.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Extracted {len(df)} users to {output_path}")
    return df


if __name__ == '__main__':
    extract_users()
