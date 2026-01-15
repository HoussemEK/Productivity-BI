"""
Master ETL Pipeline - Full Extract, Transform, Load Orchestration
Runs the complete ETL pipeline from MongoDB to SQLite Data Warehouse.

Usage:
    python run_etl_pipeline.py              # Run full pipeline
    python run_etl_pipeline.py --extract    # Run extraction only
    python run_etl_pipeline.py --transform  # Run transformation only
    python run_etl_pipeline.py --load       # Run loading only
    python run_etl_pipeline.py --report     # Generate report only
"""
import argparse
import sys
from datetime import datetime
from config import logger, QUALITY_DIR

# Import phase modules
from extract_all import run_all_extractions
from transform_all import run_all_transformations
from load_all import run_all_loads


def generate_execution_report(results, duration):
    """Generate a final execution report."""
    logger.info("Generating execution report...")
    
    report_lines = [
        "# ETL Pipeline Execution Report",
        f"",
        f"**Execution Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Total Duration:** {duration:.1f} seconds",
        "",
        "---",
        "",
        "## Phase Summary",
        "",
        "| Phase | Status | Details |",
        "|-------|--------|---------|",
    ]
    
    for phase, data in results.items():
        if isinstance(data, dict):
            status = "✅ Success" if data.get('status', 'success') == 'success' else "❌ Error"
            details = f"{data.get('count', 'N/A')} records" if 'count' in data else str(data)
        else:
            status = "✅ Success"
            details = f"{data} records" if isinstance(data, int) else str(data)
        report_lines.append(f"| {phase} | {status} | {details} |")
    
    report_lines.extend([
        "",
        "---",
        "",
        "## Data Warehouse Status",
        "",
        "The SQLite data warehouse has been populated with:",
        "",
        "- **DimPriority**: 3 priority levels (low, medium, high)",
        "- **DimDate**: 731 dates (2024-01-01 to 2025-12-31)",
        "- **DimUser**: User profiles with gamification metrics",
        "- **DimTrack**: Goals/projects with progress tracking",
        "- **FactTaskActivity**: Task completion events",
        "",
        "---",
        "",
        "## Next Steps",
        "",
        "1. Open `direction_dw.db` in Power BI Desktop",
        "2. Create DAX measures for KPIs",
        "3. Build visualizations",
        "4. Publish to Power BI Service",
    ])
    
    # Save report
    report_path = QUALITY_DIR / f"execution_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    logger.info(f"Execution report saved to {report_path}")
    return report_path


def run_full_pipeline():
    """Execute the complete ETL pipeline."""
    logger.info("=" * 70)
    logger.info("   PROJECT DIRECTION - ETL PIPELINE")
    logger.info("   MongoDB → SQLite Data Warehouse")
    logger.info("=" * 70)
    
    start_time = datetime.now()
    all_results = {}
    
    # Phase 1: Extract
    logger.info("\n[PHASE 1/3] EXTRACTION")
    logger.info("-" * 50)
    try:
        extract_results = run_all_extractions()
        all_results['Extraction'] = {'status': 'success', 'count': sum(
            v for v in extract_results.values() if isinstance(v, int)
        )}
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        all_results['Extraction'] = {'status': 'error', 'error': str(e)}
    
    # Phase 2: Transform
    logger.info("\n[PHASE 2/3] TRANSFORMATION")
    logger.info("-" * 50)
    try:
        transform_results = run_all_transformations()
        all_results['Transformation'] = {'status': 'success', 'count': sum(
            v['count'] for v in transform_results.values() if isinstance(v, dict)
        )}
    except Exception as e:
        logger.error(f"Transformation failed: {e}")
        all_results['Transformation'] = {'status': 'error', 'error': str(e)}
    
    # Phase 3: Load
    logger.info("\n[PHASE 3/3] LOADING")
    logger.info("-" * 50)
    try:
        load_results = run_all_loads()
        all_results['Loading'] = {'status': 'success', 'count': sum(
            v for v in load_results.values() if isinstance(v, int)
        )}
    except Exception as e:
        logger.error(f"Loading failed: {e}")
        all_results['Loading'] = {'status': 'error', 'error': str(e)}
    
    # Final Report
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    generate_execution_report(all_results, duration)
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("   PIPELINE COMPLETE")
    logger.info(f"   Total Duration: {duration:.1f} seconds")
    logger.info("=" * 70)
    
    return all_results


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description='Project Direction ETL Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_etl_pipeline.py              Run full pipeline
  python run_etl_pipeline.py --extract    Run extraction only
  python run_etl_pipeline.py --transform  Run transformation only
  python run_etl_pipeline.py --load       Run loading only
        """
    )
    
    parser.add_argument('--extract', action='store_true', help='Run extraction phase only')
    parser.add_argument('--transform', action='store_true', help='Run transformation phase only')
    parser.add_argument('--load', action='store_true', help='Run loading phase only')
    parser.add_argument('--report', action='store_true', help='Generate execution report only')
    
    args = parser.parse_args()
    
    # If no specific phase selected, run full pipeline
    if not any([args.extract, args.transform, args.load, args.report]):
        run_full_pipeline()
    else:
        if args.extract:
            logger.info("Running extraction phase only...")
            run_all_extractions()
        
        if args.transform:
            logger.info("Running transformation phase only...")
            run_all_transformations()
        
        if args.load:
            logger.info("Running loading phase only...")
            run_all_loads()
        
        if args.report:
            logger.info("Generating execution report...")
            generate_execution_report({}, 0)


if __name__ == '__main__':
    main()
