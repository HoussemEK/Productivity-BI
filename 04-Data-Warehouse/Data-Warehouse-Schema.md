# Data Warehouse Schema Documentation

## Database Overview
- **Database Name**: `direction_dw.db`
- **Platform**: SQLite 3
- **Location**: `04-Data-Warehouse/direction_dw.db`
- **Architecture**: Star Schema

---

## Schema Diagram

```mermaid
erDiagram
    FactTaskActivity {
        INTEGER task_key PK
        INTEGER date_key FK
        INTEGER completion_date_key FK
        INTEGER user_key FK
        INTEGER track_key FK
        INTEGER priority_key FK
        TEXT source_task_id
        INTEGER is_completed
        REAL time_to_complete_hours
    }
    DimDate {
        INTEGER date_key PK
        TEXT full_date
        INTEGER day
        INTEGER month
        INTEGER year
        TEXT day_name
        INTEGER is_weekend
    }
    DimUser {
        INTEGER user_key PK
        TEXT source_user_id
        TEXT name
        TEXT email
        INTEGER gamification_level
        INTEGER total_xp
    }
    DimTrack {
        INTEGER track_key PK
        TEXT source_track_id
        TEXT track_name
        TEXT status
        REAL progress_percentage
    }
    DimPriority {
        INTEGER priority_key PK
        TEXT priority_name
    }

    FactTaskActivity }o--|| DimDate : "date_key"
    FactTaskActivity }o--|| DimDate : "completion_date_key"
    FactTaskActivity }o--|| DimUser : "user_key"
    FactTaskActivity }o--|| DimTrack : "track_key"
    FactTaskActivity }o--|| DimPriority : "priority_key"
```

---

## Table Definitions

### 1. FactTaskActivity
Contains individual task events. Granularity: One row per task.

| Column | Type | Key | Description |
|--------|------|-----|-------------|
| `task_key` | INTEGER | PK | Surrogate key for the task |
| `date_key` | INTEGER | FK | Creation date key (links to DimDate) |
| `completion_date_key` | INTEGER | FK | Completion date key (links to DimDate, nullable) |
| `user_key` | INTEGER | FK | User key (links to DimUser) |
| `track_key` | INTEGER | FK | Track key (links to DimTrack) |
| `priority_key` | INTEGER | FK | Priority key (links to DimPriority) |
| `source_task_id` | TEXT | | Original MongoDB ObjectId |
| `is_completed` | INTEGER | | 1 = Completed, 0 = Pending |
| `time_to_complete_hours` | REAL | | Hours duration between creation and completion (nullable) |

### 2. DimDate
Standard date dimension.

| Column | Type | Key | Description |
|--------|------|-----|-------------|
| `date_key` | INTEGER | PK | Format: YYYYMMDD |
| `full_date` | TEXT | | ISO Date (YYYY-MM-DD) |
| `day` | INTEGER | | Day of month (1-31) |
| `month` | INTEGER | | Month number (1-12) |
| `month_name` | TEXT | | Month name (January, etc.) |
| `quarter` | INTEGER | | Quarter (1-4) |
| `year` | INTEGER | | Year (e.g., 2024) |
| `day_of_week` | INTEGER | | 1=Monday...7=Sunday |
| `day_name` | TEXT | | Monday, Tuesday, etc. |
| `is_weekend` | INTEGER | | 1 = Weekend, 0 = Weekday |
| `week_of_year` | INTEGER | | Week number (1-53) |

### 3. DimUser
User dimension showing profile and gamification status.

| Column | Type | Key | Description |
|--------|------|-----|-------------|
| `user_key` | INTEGER | PK | Surrogate key |
| `source_user_id` | TEXT | | Original MongoDB ObjectId |
| `name` | TEXT | | User's full name |
| `email` | TEXT | | User's email address |
| `registration_date` | TEXT | | Date of account creation |
| `gamification_level` | INTEGER | | Current user level |
| `total_xp` | INTEGER | | Total experience points |
| `current_streak` | INTEGER | | Current daily streak count |
| `longest_streak` | INTEGER | | Longest daily streak record |

### 4. DimTrack
Track/Goal dimension showing progress.

| Column | Type | Key | Description |
|--------|------|-----|-------------|
| `track_key` | INTEGER | PK | Surrogate key |
| `source_track_id` | TEXT | | Original MongoDB ObjectId. 'NO_TRACK' for tasks without track |
| `track_name` | TEXT | | Name of the track/goal |
| `status` | TEXT | | active, completed, archived |
| `current_level` | INTEGER | | Current level achieved |
| `target_level` | INTEGER | | Target level to complete |
| `progress_percentage` | REAL | | Calculated progress % (0.0 - 100.0) |

### 5. DimPriority
Static dimension for task priority levels.

| Column | Type | Key | Description |
|--------|------|-----|-------------|
| `priority_key` | INTEGER | PK | 1=Low, 2=Medium, 3=High |
| `priority_name` | TEXT | | 'low', 'medium', 'high' |
| `priority_order` | INTEGER | | Sort order for visualizations |

---

## Data Volume (Initial Load)
- **FactTaskActivity**: ~2,700 rows
- **DimDate**: 731 rows
- **DimUser**: 50 rows
- **DimTrack**: 180 rows
- **DimPriority**: 3 rows
