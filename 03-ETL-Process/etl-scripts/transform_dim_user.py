"""
Transform DimUser - User Dimension
Transforms user data and enriches with gamification metrics.
"""
import pandas as pd
from config import STAGING_DIR, logger


def transform_dim_user():
    """Transform users and gamification data into DimUser dimension."""
    logger.info("Starting transformation: DimUser")
    
    # Load staging data
    users_path = STAGING_DIR / 'users_raw.csv'
    gamification_path = STAGING_DIR / 'gamification_raw.csv'
    
    users_df = pd.read_csv(users_path)
    gamification_df = pd.read_csv(gamification_path)
    
    logger.info(f"Loaded {len(users_df)} users, {len(gamification_df)} gamification records")
    
    # === DATA CLEANING ===
    
    # Remove duplicates based on _id
    users_df = users_df.drop_duplicates(subset=['_id'])
    
    # Handle missing values
    users_df['name'] = users_df['name'].fillna('Unknown User')
    users_df['email'] = users_df['email'].fillna('unknown@example.com')
    
    # Standardize text - trim whitespace
    users_df['name'] = users_df['name'].str.strip()
    users_df['email'] = users_df['email'].str.strip().str.lower()
    
    # === MERGE WITH GAMIFICATION ===
    
    # Prepare gamification data
    gamification_df = gamification_df.rename(columns={'userId': 'user_id_gam'})
    
    # Merge on user ID
    merged_df = users_df.merge(
        gamification_df[['user_id_gam', 'xp', 'level', 'currentStreak', 'longestStreak']],
        left_on='_id',
        right_on='user_id_gam',
        how='left'
    )
    
    # Fill missing gamification values with defaults
    merged_df['xp'] = merged_df['xp'].fillna(0).astype(int)
    merged_df['level'] = merged_df['level'].fillna(1).astype(int)
    merged_df['currentStreak'] = merged_df['currentStreak'].fillna(0).astype(int)
    merged_df['longestStreak'] = merged_df['longestStreak'].fillna(0).astype(int)
    
    # === CREATE DIMENSION TABLE ===
    
    dim_user = pd.DataFrame({
        'user_key': range(1, len(merged_df) + 1),  # Surrogate key
        'source_user_id': merged_df['_id'],
        'name': merged_df['name'],
        'email': merged_df['email'],
        'registration_date': merged_df['createdAt'],
        'gamification_level': merged_df['level'],
        'total_xp': merged_df['xp'],
        'current_streak': merged_df['currentStreak'],
        'longest_streak': merged_df['longestStreak']
    })
    
    # Save to staging
    output_path = STAGING_DIR / 'dim_user.csv'
    dim_user.to_csv(output_path, index=False)
    
    logger.info(f"Transformed {len(dim_user)} user dimension records")
    return dim_user


if __name__ == '__main__':
    transform_dim_user()
