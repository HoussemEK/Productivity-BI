# Star Schema Design

## Overview

This document describes the star schema design for the **Project Direction** data warehouse. The schema is optimized for analyzing user productivity, task completion, and goal tracking.

---

## Grain Statement

**Grain**: One row per **task** at the time of its creation or completion snapshot.

This grain allows us to analyze:
- Task completion trends over time
- User productivity patterns
- Track/goal progress
- Priority distribution

---

## Fact Table: FactTaskActivity

### Purpose
The central fact table captures task-level activity metrics, enabling analysis of productivity and goal achievement.

### Columns

| Column | Type | Description |
|--------|------|-------------|
| `task_key` | INTEGER PRIMARY KEY | Surrogate key (auto-increment) |
| `date_key` | INTEGER | FK → DimDate (task creation date) |
| `completion_date_key` | INTEGER | FK → DimDate (completion date, NULL if not completed) |
| `user_key` | INTEGER | FK → DimUser |
| `track_key` | INTEGER | FK → DimTrack (NULL if task not linked to track) |
| `priority_key` | INTEGER | FK → DimPriority |
| `source_task_id` | TEXT | Original MongoDB _id for traceability |
| `is_completed` | INTEGER | 1 = completed, 0 = pending |
| `time_to_complete_hours` | REAL | Hours between creation and completion (NULL if not completed) |

### Measures
- `COUNT(*)` → Total Tasks
- `SUM(is_completed)` → Completed Tasks
- `AVG(time_to_complete_hours)` → Avg Time to Complete

### Sample Data

| task_key | date_key | completion_date_key | user_key | track_key | priority_key | is_completed | time_to_complete_hours |
|----------|----------|---------------------|----------|-----------|--------------|--------------|------------------------|
| 1 | 20240115 | 20240116 | 12 | 5 | 2 | 1 | 18.5 |
| 2 | 20240115 | NULL | 12 | 5 | 1 | 0 | NULL |
| 3 | 20240116 | 20240116 | 8 | NULL | 3 | 1 | 2.3 |

---

## Dimension Table: DimDate

### Purpose
Provides time intelligence for trend analysis, filtering by month/quarter/year, and identifying patterns (weekends, holidays).

### Columns

| Column | Type | Description |
|--------|------|-------------|
| `date_key` | INTEGER PRIMARY KEY | YYYYMMDD format (e.g., 20240115) |
| `full_date` | TEXT | ISO date string (YYYY-MM-DD) |
| `day` | INTEGER | Day of month (1-31) |
| `month` | INTEGER | Month number (1-12) |
| `month_name` | TEXT | Full month name (January, February...) |
| `quarter` | INTEGER | Quarter number (1-4) |
| `year` | INTEGER | 4-digit year |
| `day_of_week` | INTEGER | 1=Monday, 7=Sunday |
| `day_name` | TEXT | Full day name (Monday, Tuesday...) |
| `is_weekend` | INTEGER | 1 = Saturday/Sunday, 0 = Weekday |
| `week_of_year` | INTEGER | ISO week number (1-53) |

### Sample Data

| date_key | full_date | day | month | month_name | quarter | year | day_of_week | day_name | is_weekend |
|----------|-----------|-----|-------|------------|---------|------|-------------|----------|------------|
| 20240115 | 2024-01-15 | 15 | 1 | January | 1 | 2024 | 1 | Monday | 0 |
| 20240120 | 2024-01-20 | 20 | 1 | January | 1 | 2024 | 6 | Saturday | 1 |

---

## Dimension Table: DimUser

### Purpose
Contains user demographic and engagement attributes for segmentation and filtering.

### Columns

| Column | Type | Description |
|--------|------|-------------|
| `user_key` | INTEGER PRIMARY KEY | Surrogate key |
| `source_user_id` | TEXT | Original MongoDB _id |
| `name` | TEXT | User display name |
| `email` | TEXT | User email |
| `registration_date` | TEXT | Date user registered (ISO format) |
| `gamification_level` | INTEGER | Current level from Gamification collection |
| `total_xp` | INTEGER | Total XP earned |
| `current_streak` | INTEGER | Current activity streak |
| `longest_streak` | INTEGER | Longest streak achieved |

### Sample Data

| user_key | source_user_id | name | email | registration_date | gamification_level | total_xp | current_streak |
|----------|----------------|------|-------|-------------------|-------------------|----------|----------------|
| 1 | 507f1f77bcf86cd799439011 | Alice Johnson | alice@example.com | 2024-01-01 | 5 | 1250 | 7 |
| 2 | 507f1f77bcf86cd799439012 | Bob Smith | bob@example.com | 2024-02-15 | 3 | 450 | 2 |

---

## Dimension Table: DimTrack

### Purpose
Represents goals/projects that organize tasks, allowing analysis of goal completion rates.

### Columns

| Column | Type | Description |
|--------|------|-------------|
| `track_key` | INTEGER PRIMARY KEY | Surrogate key |
| `source_track_id` | TEXT | Original MongoDB _id |
| `track_name` | TEXT | Name of the track/goal |
| `status` | TEXT | active, completed, or archived |
| `current_level` | INTEGER | User's current progress level |
| `target_level` | INTEGER | Target level to complete the track |
| `progress_percentage` | REAL | (current_level / target_level) * 100 |

### Sample Data

| track_key | source_track_id | track_name | status | current_level | target_level | progress_percentage |
|-----------|-----------------|------------|--------|---------------|--------------|---------------------|
| 1 | 507f1f77bcf86cd799439021 | Learn Python | active | 3 | 5 | 60.0 |
| 2 | 507f1f77bcf86cd799439022 | Morning Routine | completed | 5 | 5 | 100.0 |

---

## Dimension Table: DimPriority

### Purpose
Simple lookup table for task priority levels.

### Columns

| Column | Type | Description |
|--------|------|-------------|
| `priority_key` | INTEGER PRIMARY KEY | Surrogate key |
| `priority_name` | TEXT | low, medium, high |
| `priority_order` | INTEGER | Sort order (1=low, 2=medium, 3=high) |

### Sample Data

| priority_key | priority_name | priority_order |
|--------------|---------------|----------------|
| 1 | low | 1 |
| 2 | medium | 2 |
| 3 | high | 3 |

---

## Relationships

```
DimDate (date_key) ──────< FactTaskActivity (date_key)
DimDate (date_key) ──────< FactTaskActivity (completion_date_key)
DimUser (user_key) ──────< FactTaskActivity (user_key)
DimTrack (track_key) ────< FactTaskActivity (track_key)
DimPriority (priority_key) ──< FactTaskActivity (priority_key)
```

All relationships are **one-to-many** from dimension to fact.

---

## Indexes

```sql
CREATE INDEX idx_fact_date ON FactTaskActivity(date_key);
CREATE INDEX idx_fact_user ON FactTaskActivity(user_key);
CREATE INDEX idx_fact_track ON FactTaskActivity(track_key);
CREATE INDEX idx_fact_priority ON FactTaskActivity(priority_key);
CREATE INDEX idx_fact_completed ON FactTaskActivity(is_completed);
```
