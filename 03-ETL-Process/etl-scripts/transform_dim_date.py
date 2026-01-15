"""
Transform DimDate - Generate Date Dimension
Creates a complete date dimension table from a date range.
"""
import pandas as pd
from datetime import datetime, timedelta
from config import STAGING_DIR, DATE_RANGE_START, DATE_RANGE_END, logger


def generate_date_dimension():
    """Generate a date dimension table for the specified date range."""
    logger.info("Starting transformation: DimDate")
    
    start_date = datetime.strptime(DATE_RANGE_START, '%Y-%m-%d')
    end_date = datetime.strptime(DATE_RANGE_END, '%Y-%m-%d')
    
    dates = []
    current_date = start_date
    
    while current_date <= end_date:
        # Generate date key in YYYYMMDD format
        date_key = int(current_date.strftime('%Y%m%d'))
        
        # Determine day of week (1=Monday, 7=Sunday)
        day_of_week = current_date.isoweekday()
        
        # Day names
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        # Month names
        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                       'July', 'August', 'September', 'October', 'November', 'December']
        
        dates.append({
            'date_key': date_key,
            'full_date': current_date.strftime('%Y-%m-%d'),
            'day': current_date.day,
            'month': current_date.month,
            'month_name': month_names[current_date.month - 1],
            'quarter': (current_date.month - 1) // 3 + 1,
            'year': current_date.year,
            'day_of_week': day_of_week,
            'day_name': day_names[day_of_week - 1],
            'is_weekend': 1 if day_of_week >= 6 else 0,
            'week_of_year': current_date.isocalendar()[1]
        })
        
        current_date += timedelta(days=1)
    
    df = pd.DataFrame(dates)
    
    # Save to staging
    output_path = STAGING_DIR / 'dim_date.csv'
    df.to_csv(output_path, index=False)
    
    logger.info(f"Generated {len(df)} date records ({DATE_RANGE_START} to {DATE_RANGE_END})")
    return df


if __name__ == '__main__':
    generate_date_dimension()
