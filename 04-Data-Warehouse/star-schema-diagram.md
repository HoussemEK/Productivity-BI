# Star Schema Visual Diagram

The star schema for the Project Direction data warehouse follows the classic dimensional modeling pattern with one central fact table surrounded by dimension tables.

```mermaid
erDiagram
    DimDate {
        INTEGER date_key PK
        TEXT full_date
        INTEGER day
        INTEGER month
        TEXT month_name
        INTEGER quarter
        INTEGER year
        INTEGER day_of_week
        TEXT day_name
        INTEGER is_weekend
        INTEGER week_of_year
    }
    
    DimUser {
        INTEGER user_key PK
        TEXT source_user_id
        TEXT name
        TEXT email
        TEXT registration_date
        INTEGER gamification_level
        INTEGER total_xp
        INTEGER current_streak
        INTEGER longest_streak
    }
    
    DimTrack {
        INTEGER track_key PK
        TEXT source_track_id
        TEXT track_name
        TEXT status
        INTEGER current_level
        INTEGER target_level
        REAL progress_percentage
    }
    
    DimPriority {
        INTEGER priority_key PK
        TEXT priority_name
        INTEGER priority_order
    }
    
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
    
    DimDate ||--o{ FactTaskActivity : "date_key"
    DimDate ||--o{ FactTaskActivity : "completion_date_key"
    DimUser ||--o{ FactTaskActivity : "user_key"
    DimTrack ||--o{ FactTaskActivity : "track_key"
    DimPriority ||--o{ FactTaskActivity : "priority_key"
```

## Diagram Description

| Table | Role | Key Metrics |
|-------|------|-------------|
| **FactTaskActivity** | Fact Table | Task counts, completion rates, time to complete |
| **DimDate** | Time Dimension | Day, month, quarter, year, weekday/weekend |
| **DimUser** | User Dimension | Name, XP, level, streak |
| **DimTrack** | Goal Dimension | Track name, status, progress |
| **DimPriority** | Priority Dimension | Low, medium, high |
