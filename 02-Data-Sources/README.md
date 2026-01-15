# Data Generation README

## Overview

This directory contains scripts and data for the BI Project data sources.

## Directory Structure

```
02-Data-Sources/
├── scripts/          # Data generation and export scripts
├── raw-data/         # Exported CSV/JSON files
├── backup/           # Backup copies of source data
└── README.md         # This file
```

## Data Generation Script

### Prerequisites

```bash
cd ../../server
npm install @faker-js/faker --save-dev
```

### Running the Script

```bash
# From the server directory
node ../BI-Project/02-Data-Sources/scripts/generate-data.js
```

### Configuration

The script generates the following data volumes (configurable in `generate-data.js`):

- **Users**: 50
- **Tasks per user**: 20-100 (avg ~60)
- **Tracks per user**: 2-5 (avg ~3)
- **Categories per user**: 3-8 (avg ~5)
- **Challenges per user**: 5-20 (avg ~12)
- **Reflections per user**: 10-50 (avg ~30)

**Total Expected Records**: ~5,000-7,000 across all collections

### Historical Data

- Data spans **180 days** (6 months) of historical activity
- Timestamps are randomized within realistic ranges
- Completion rates and patterns simulate real user behavior

## Data Export Commands

### Export to CSV (for ETL staging)

```bash
# Export Users
mongoexport --db=direction --collection=users --type=csv --fields=_id,email,name,createdAt,updatedAt --out=raw-data/users.csv

# Export Tasks
mongoexport --db=direction --collection=tasks --type=csv --fields=_id,userId,title,completed,priority,trackId,trackLevel,createdAt,updatedAt --out=raw-data/tasks.csv

# Export Tracks
mongoexport --db=direction --collection=tracks --type=csv --fields=_id,userId,name,status,currentLevel,targetLevel,createdAt,completedAt --out=raw-data/tracks.csv

# Export Gamification
mongoexport --db=direction --collection=gamifications --type=csv --fields=_id,userId,xp,level,totalTasksCompleted,totalChallengesCompleted,currentStreak,longestStreak --out=raw-data/gamification.csv

# Export Challenges
mongoexport --db=direction --collection=challenges --type=csv --fields=_id,userId,title,difficulty,category,status,xpAwarded,createdAt,completedAt --out=raw-data/challenges.csv
```

### Export to JSON (for backup)

```bash
mongodump --db=direction --out=backup/
```

## Data Quality Notes

- All foreign key relationships are maintained
- Dates follow chronological order (createdAt < updatedAt < completedAt)
- Completion rates: ~60% for tasks, ~40% for challenges
- 70% of tasks are linked to tracks
- 50% of tasks have categories assigned


