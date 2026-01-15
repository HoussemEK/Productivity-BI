# Data Warehouse - SQLite

## SGBD Choice: SQLite

SQLite was chosen for this BI project.

---

## Database File

The data warehouse will be stored at:
```
04-Data-Warehouse/direction_dw.db
```

## Star Schema Overview

```
                    ┌─────────────┐
                    │   DimDate   │
                    │  date_key   │
                    └──────┬──────┘
                           │
┌─────────────┐     ┌──────┴──────┐     ┌─────────────┐
│   DimUser   │─────│FactTaskActivity │─────│  DimTrack   │
│  user_key   │     │   task_key   │     │  track_key  │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │ DimPriority │
                    │priority_key │
                    └─────────────┘
```

## Connection String (for Python)

```python
import sqlite3
conn = sqlite3.connect('direction_dw.db')
```
