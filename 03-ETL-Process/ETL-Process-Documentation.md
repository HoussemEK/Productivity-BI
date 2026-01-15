# ETL Process Documentation

## Overview

This document provides comprehensive documentation for the **Project Direction** ETL (Extract, Transform, Load) process. The ETL pipeline moves data from the MongoDB application database to a SQLite analytical data warehouse.

---

## Architecture Summary

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│    EXTRACT      │────▶│   TRANSFORM     │────▶│      LOAD       │
│                 │     │                 │     │                 │
│  MongoDB/CSV    │     │  Python/Pandas  │     │  SQLite DW      │
│  → Staging      │     │  → Clean Data   │     │  → Star Schema  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

---

## 1. Extraction Phase

### Source Systems

| Collection | Records | Description |
|------------|---------|-------------|
| `users` | ~50 | User accounts |
| `tasks` | ~2,700 | Task/todo items |
| `tracks` | ~180 | Goals/projects |
| `gamifications` | ~50 | XP, levels, streaks |
| `challenges` | ~580 | Gamified quests |

### Extraction Scripts

| Script | Purpose |
|--------|---------|
| `extract_users.py` | Extract user accounts |
| `extract_tasks.py` | Extract tasks with nullable trackId handling |
| `extract_tracks.py` | Extract goals/projects |
| `extract_gamification.py` | Extract XP and streak data |
| `extract_challenges.py` | Extract gamified challenges |
| `extract_all.py` | Master extraction orchestration |

### Extraction Method

- **Primary**: Direct MongoDB query via PyMongo
- **Fallback**: Pre-exported CSV files from `02-Data-Sources/raw-data/`

### Output

Staging CSV files in `03-ETL-Process/staging/`:
- `users_raw.csv`
- `tasks_raw.csv`
- `tracks_raw.csv`
- `gamification_raw.csv`
- `challenges_raw.csv`

---

## 2. Transformation Phase

### Transformation Scripts

| Script | Output | Purpose |
|--------|--------|---------|
| `transform_dim_date.py` | `dim_date.csv` | Generate date dimension (2024-2025) |
| `transform_dim_user.py` | `dim_user.csv` | Merge users + gamification |
| `transform_dim_track.py` | `dim_track.csv` | Calculate progress percentages |
| `transform_fact_task_activity.py` | `fact_task_activity.csv` | Build fact table with key lookups |
| `transform_all.py` | Quality report | Master orchestration |

### Transformation Rules Applied

#### Data Cleaning
- **Remove duplicates**: Based on `_id` field
- **Handle nulls**: 
  - `priority` → default 'medium'
  - `trackId` → default 0 (No Track)
  - Gamification fields → default 0
- **Standardize text**: Lowercase, trim whitespace

#### Data Type Conversions
- `ObjectId` → `String` for source ID traceability
- `Boolean` → `Integer` (0/1) for SQLite compatibility
- `DateTime` → `Integer` date_key (YYYYMMDD format)

#### Calculated Fields
| Field | Calculation |
|-------|-------------|
| `time_to_complete_hours` | `(updatedAt - createdAt) / 3600` |
| `progress_percentage` | `(currentLevel / targetLevel) * 100` |
| `is_completed` | `1 if completed else 0` |

#### Surrogate Key Generation
- `user_key`: Auto-increment starting at 1
- `track_key`: Auto-increment starting at 1 (0 = No Track)
- `task_key`: Auto-increment starting at 1
- `date_key`: YYYYMMDD integer format

### Data Quality Issues Resolved

| Issue | Resolution | Records Affected |
|-------|------------|------------------|
| Missing priority | Default to 'medium' | ~5% of tasks |
| Null trackId | Map to track_key=0 | ~30% of tasks |
| Invalid status values | Normalize to valid enum | <1% |
| Future dates | Filtered out | 0 |

---

## 3. Loading Phase

### Loading Scripts

| Script | Purpose |
|--------|---------|
| `load_dimensions.py` | Load all dimension tables |
| `load_facts.py` | Load fact table |
| `load_all.py` | Master loading + verification |

### Load Strategy

**Truncate and Load (Full Refresh)**

1. Disable foreign key constraints
2. DELETE all rows from target table
3. INSERT new rows from staging
4. Re-enable foreign key constraints
5. Verify referential integrity

### Target Tables

| Table | Records | Load Time |
|-------|---------|-----------|
| DimPriority | 3 | <1s |
| DimDate | 731 | <1s |
| DimUser | 50 | <1s |
| DimTrack | 180 | <1s |
| FactTaskActivity | 2,701 | <1s |

**Total Load Time**: ~0.4 seconds

---

## 4. Execution Instructions

### Prerequisites

```bash
# Activate virtual environment
cd 03-ETL-Process
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Ensure MongoDB is running (optional - uses fallback if not)
```

### Run Full Pipeline

```bash
python etl-scripts/run_etl_pipeline.py
```

### Run Individual Phases

```bash
# Extraction only
python etl-scripts/run_etl_pipeline.py --extract

# Transformation only
python etl-scripts/run_etl_pipeline.py --transform

# Loading only
python etl-scripts/run_etl_pipeline.py --load
```

### Output Locations

| Output | Location |
|--------|----------|
| Staging CSVs | `03-ETL-Process/staging/` |
| Logs | `03-ETL-Process/logs/` |
| Quality Reports | `03-ETL-Process/quality-reports/` |
| Data Warehouse | `04-Data-Warehouse/direction_dw.db` |

---

## 5. Key Metrics

### Pipeline Performance

- **Total Records Processed**: ~3,700
- **Total Execution Time**: ~4 seconds
- **Records per Second**: ~925

### Data Quality Metrics

- **Task Completion Rate**: 59.9%
- **Orphan Records**: 0
- **Foreign Key Violations**: 0

---

## 6. Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "No users found in MongoDB" | MongoDB not running | Uses CSV fallback automatically |
| Unicode encode error | Windows encoding | Fixed with `encoding='utf-8'` |
| Foreign key constraint failed | Load order wrong | Dimensions load before facts |

### Logs

All ETL operations are logged to `03-ETL-Process/logs/` with timestamps:
```
etl_20260114_053128.log
```
