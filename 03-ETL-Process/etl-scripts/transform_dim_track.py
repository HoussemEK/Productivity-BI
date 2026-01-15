"""
Transform DimTrack - Track/Goal Dimension
Transforms track data with progress calculations.
"""
import pandas as pd
from config import STAGING_DIR, logger


def transform_dim_track():
    """Transform tracks data into DimTrack dimension."""
    logger.info("Starting transformation: DimTrack")
    
    # Load staging data
    tracks_path = STAGING_DIR / 'tracks_raw.csv'
    tracks_df = pd.read_csv(tracks_path)
    
    logger.info(f"Loaded {len(tracks_df)} tracks")
    
    # === DATA CLEANING ===
    
    # Remove duplicates
    tracks_df = tracks_df.drop_duplicates(subset=['_id'])
    
    # Handle missing values
    tracks_df['name'] = tracks_df['name'].fillna('Unnamed Track')
    tracks_df['status'] = tracks_df['status'].fillna('active')
    tracks_df['currentLevel'] = tracks_df['currentLevel'].fillna(1)
    tracks_df['targetLevel'] = tracks_df['targetLevel'].fillna(5)
    
    # Standardize status values
    tracks_df['status'] = tracks_df['status'].str.strip().str.lower()
    valid_statuses = ['active', 'completed', 'archived']
    tracks_df.loc[~tracks_df['status'].isin(valid_statuses), 'status'] = 'active'
    
    # === CALCULATED FIELDS ===
    
    # Progress percentage
    tracks_df['progress_percentage'] = (
        tracks_df['currentLevel'] / tracks_df['targetLevel'] * 100
    ).round(2)
    
    # Cap at 100%
    tracks_df.loc[tracks_df['progress_percentage'] > 100, 'progress_percentage'] = 100.0
    
    # === CREATE DIMENSION TABLE ===
    
    dim_track = pd.DataFrame({
        'track_key': range(1, len(tracks_df) + 1),  # Surrogate key (starts at 1, 0 reserved for "No Track")
        'source_track_id': tracks_df['_id'],
        'track_name': tracks_df['name'],
        'status': tracks_df['status'],
        'current_level': tracks_df['currentLevel'].astype(int),
        'target_level': tracks_df['targetLevel'].astype(int),
        'progress_percentage': tracks_df['progress_percentage']
    })
    
    # Save to staging
    output_path = STAGING_DIR / 'dim_track.csv'
    dim_track.to_csv(output_path, index=False)
    
    logger.info(f"Transformed {len(dim_track)} track dimension records")
    return dim_track


if __name__ == '__main__':
    transform_dim_track()
