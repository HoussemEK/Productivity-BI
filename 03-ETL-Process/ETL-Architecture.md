# ETL Architecture

## Overview

This document describes the Extract, Transform, Load (ETL) architecture for the **Project Direction** data warehouse. The ETL process moves data from the MongoDB source database to the SQLite analytical data warehouse.

---

## ETL Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SOURCE LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  MongoDB (direction)                                                         │
│  ├── users          → User accounts and settings                            │
│  ├── tasks          → Core work items                                       │
│  ├── tracks         → Goals/projects                                        │
│  ├── gamifications  → XP, levels, streaks                                   │
│  └── challenges     → Gamified quests                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ EXTRACT
┌─────────────────────────────────────────────────────────────────────────────┐
│                              STAGING LAYER                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  CSV Files (03-ETL-Process/staging/)                                         │
│  ├── users_raw.csv                                                          │
│  ├── tasks_raw.csv                                                          │
│  ├── tracks_raw.csv                                                         │
│  └── gamification_raw.csv                                                   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ TRANSFORM
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TRANSFORMATION LAYER                               │
├─────────────────────────────────────────────────────────────────────────────┤
│  Python/Pandas Processing:                                                   │
│  ├── Data Cleaning (nulls, duplicates, types)                               │
│  ├── Date Key Generation (YYYYMMDD format)                                  │
│  ├── Surrogate Key Assignment                                               │
│  ├── Calculated Fields (time_to_complete, progress_pct)                     │
│  └── Dimension Lookups and Key Mapping                                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ LOAD
┌─────────────────────────────────────────────────────────────────────────────┐
│                              TARGET LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  SQLite Data Warehouse (direction_dw.db)                                     │
│  ├── DimDate         (generated date range)                                 │
│  ├── DimUser         (from users + gamifications)                           │
│  ├── DimTrack        (from tracks)                                          │
│  ├── DimPriority     (static lookup)                                        │
│  └── FactTaskActivity (from tasks)                                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Source Systems

| Collection | Documents | Key Fields | Usage |
|------------|-----------|------------|-------|
| `users` | ~50 | _id, name, email, createdAt | DimUser |
| `tasks` | ~2,700 | _id, userId, trackId, priority, completed, createdAt, updatedAt | FactTaskActivity |
| `tracks` | ~180 | _id, userId, name, status, currentLevel, targetLevel | DimTrack |
| `gamifications` | ~50 | _id, userId, xp, level, currentStreak, longestStreak | DimUser (enrichment) |
| `challenges` | ~580 | _id, userId, difficulty, status, xpAwarded | Future: FactChallengeActivity |

---

## Extraction Method

**Approach**: Direct MongoDB Query via PyMongo

```python
from pymongo import MongoClient

client = MongoClient(MONGODB_URI)
db = client['direction']

# Extract all tasks
tasks_cursor = db.tasks.find({})
tasks_df = pd.DataFrame(list(tasks_cursor))
```

**Benefits**:
- Real-time data access
- No intermediate file dependencies
- Query filtering at source (date ranges, status)

---

## Transformation Rules

### 1. Data Cleaning

| Rule | Description | Implementation |
|------|-------------|----------------|
| Remove Duplicates | Drop rows with duplicate `_id` | `df.drop_duplicates(subset=['_id'])` |
| Handle Nulls | Fill missing priorities with 'medium' | `df['priority'].fillna('medium')` |
| Standardize Text | Lowercase priority values | `df['priority'].str.lower()` |
| Type Conversion | Convert ObjectId to string | `df['_id'].astype(str)` |

### 2. Date Key Generation

```python
def to_date_key(date_value):
    """Convert datetime to YYYYMMDD integer key"""
    if pd.isna(date_value):
        return None
    return int(date_value.strftime('%Y%m%d'))
```

### 3. Calculated Fields

| Field | Calculation |
|-------|-------------|
| `time_to_complete_hours` | `(updatedAt - createdAt).total_seconds() / 3600` |
| `progress_percentage` | `(currentLevel / targetLevel) * 100` |
| `is_completed` | `1 if completed == True else 0` |

### 4. Surrogate Key Mapping

Dimension tables use auto-increment surrogate keys. A lookup dictionary maps source `_id` to `*_key`:

```python
user_key_map = dict(zip(dim_user['source_user_id'], dim_user['user_key']))
```

---

## Target Tables

| Table | Load Strategy | Row Count (Expected) |
|-------|---------------|----------------------|
| DimDate | Generate (2024-01-01 to 2025-12-31) | ~730 |
| DimPriority | Static Insert (3 rows) | 3 |
| DimUser | Full Refresh | ~50 |
| DimTrack | Full Refresh | ~180 |
| FactTaskActivity | Full Refresh | ~2,700 |

**Load Strategy**: Full Refresh (truncate + insert)
- Simple and reliable
- Appropriate for dataset size
- No complex change detection needed

---

## Error Handling Strategy

1. **Logging**: All operations logged to `logs/etl_YYYYMMDD_HHMMSS.log`
2. **Try/Except Blocks**: Wrap each phase in error handlers
3. **Validation Checks**:
   - Row count verification before/after load
   - Foreign key constraint validation
   - Null check on required fields
4. **Rollback**: On failure, restore from backup (if available)

```python
try:
    load_dimension(df, 'DimUser')
    logger.info(f"Loaded {len(df)} rows to DimUser")
except Exception as e:
    logger.error(f"Failed to load DimUser: {e}")
    raise
```

---

## Scheduling Approach

**Current**: Manual execution (`python run_etl_pipeline.py`)

**Future Options**:
- Windows Task Scheduler (for periodic runs)
- Python `schedule` library (for in-process scheduling)
- Cron job (on Linux/macOS)

---

## Execution Order

```
1. Generate DimDate (if not exists)
2. Insert DimPriority (static data)
3. Extract + Transform + Load DimUser
4. Extract + Transform + Load DimTrack
5. Extract + Transform + Load FactTaskActivity
6. Generate quality report
7. Log completion status
```
