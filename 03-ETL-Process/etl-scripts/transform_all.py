"""
Transform All - Master Transformation Script
Runs all transformation scripts in correct order and generates quality report.
"""
import pandas as pd
from datetime import datetime
from config import logger, STAGING_DIR, QUALITY_DIR

from transform_dim_date import generate_date_dimension
from transform_dim_user import transform_dim_user
from transform_dim_track import transform_dim_track
from transform_fact_task_activity import transform_fact_task_activity


def generate_quality_report(results):
    """Generate a data quality report."""
    logger.info("Generating data quality report...")
    
    report_lines = [
        "# Data Quality Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Transformation Summary",
        "",
        "| Table | Records | Status |",
        "|-------|---------|--------|",
    ]
    
    for table, info in results.items():
        status = "✅ OK" if info['status'] == 'success' else "❌ ERROR"
        report_lines.append(f"| {table} | {info['count']} | {status} |")
    
    report_lines.extend([
        "",
        "## Data Quality Checks",
        "",
    ])
    
    # Load and analyze fact table
    try:
        fact_path = STAGING_DIR / 'fact_task_activity.csv'
        if fact_path.exists():
            fact_df = pd.read_csv(fact_path)
            
            # Check for nulls in required fields
            null_checks = {
                'date_key': fact_df['date_key'].isna().sum(),
                'user_key': fact_df['user_key'].isna().sum(),
                'priority_key': fact_df['priority_key'].isna().sum(),
            }
            
            report_lines.append("### Null Value Checks (FactTaskActivity)")
            report_lines.append("")
            report_lines.append("| Column | Null Count | Status |")
            report_lines.append("|--------|------------|--------|")
            
            for col, null_count in null_checks.items():
                status = "✅ OK" if null_count == 0 else f"⚠️ {null_count} nulls"
                report_lines.append(f"| {col} | {null_count} | {status} |")
            
            # Completion statistics
            completed = fact_df['is_completed'].sum()
            total = len(fact_df)
            completion_rate = (completed / total * 100) if total > 0 else 0
            
            report_lines.extend([
                "",
                "### Key Metrics",
                "",
                f"- **Total Tasks**: {total}",
                f"- **Completed Tasks**: {completed}",
                f"- **Completion Rate**: {completion_rate:.1f}%",
            ])
            
            # Average time to complete (for completed tasks)
            completed_df = fact_df[fact_df['is_completed'] == 1]
            if len(completed_df) > 0:
                avg_time = completed_df['time_to_complete_hours'].mean()
                if pd.notna(avg_time):
                    report_lines.append(f"- **Avg Time to Complete**: {avg_time:.1f} hours")
    
    except Exception as e:
        report_lines.append(f"Error analyzing fact table: {e}")
    
    # Save report
    report_path = QUALITY_DIR / f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    logger.info(f"Quality report saved to {report_path}")
    return report_path


def run_all_transformations():
    """Execute all transformation scripts in order."""
    logger.info("=" * 60)
    logger.info("STARTING TRANSFORMATION PHASE")
    logger.info("=" * 60)
    
    results = {}
    
    # 1. Generate DimDate (no dependencies)
    try:
        df = generate_date_dimension()
        results['DimDate'] = {'count': len(df), 'status': 'success'}
    except Exception as e:
        logger.error(f"Failed to transform DimDate: {e}")
        results['DimDate'] = {'count': 0, 'status': 'error'}
    
    # 2. Transform DimUser (depends on users + gamification extract)
    try:
        df = transform_dim_user()
        results['DimUser'] = {'count': len(df), 'status': 'success'}
    except Exception as e:
        logger.error(f"Failed to transform DimUser: {e}")
        results['DimUser'] = {'count': 0, 'status': 'error'}
    
    # 3. Transform DimTrack (depends on tracks extract)
    try:
        df = transform_dim_track()
        results['DimTrack'] = {'count': len(df), 'status': 'success'}
    except Exception as e:
        logger.error(f"Failed to transform DimTrack: {e}")
        results['DimTrack'] = {'count': 0, 'status': 'error'}
    
    # 4. Transform FactTaskActivity (depends on DimUser + DimTrack)
    try:
        df = transform_fact_task_activity()
        results['FactTaskActivity'] = {'count': len(df), 'status': 'success'}
    except Exception as e:
        logger.error(f"Failed to transform FactTaskActivity: {e}")
        results['FactTaskActivity'] = {'count': 0, 'status': 'error'}
    
    # Generate quality report
    generate_quality_report(results)
    
    # Summary
    logger.info("=" * 60)
    logger.info("TRANSFORMATION PHASE COMPLETE")
    logger.info("=" * 60)
    logger.info("Summary:")
    for table, info in results.items():
        logger.info(f"  {table}: {info['count']} records ({info['status']})")
    
    return results


if __name__ == '__main__':
    run_all_transformations()
