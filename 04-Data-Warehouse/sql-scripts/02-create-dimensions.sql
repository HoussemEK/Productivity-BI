-- =============================================
-- DimPriority - Priority Lookup Table
-- =============================================
DROP TABLE IF EXISTS DimPriority;
CREATE TABLE DimPriority (
    priority_key INTEGER PRIMARY KEY,
    priority_name TEXT NOT NULL,
    priority_order INTEGER NOT NULL
);

INSERT INTO DimPriority (priority_key, priority_name, priority_order) VALUES
(1, 'low', 1),
(2, 'medium', 2),
(3, 'high', 3);

-- =============================================
-- DimDate - Date Dimension
-- =============================================
DROP TABLE IF EXISTS DimDate;
CREATE TABLE DimDate (
    date_key INTEGER PRIMARY KEY,  -- YYYYMMDD format
    full_date TEXT NOT NULL,        -- YYYY-MM-DD
    day INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    quarter INTEGER NOT NULL,
    year INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,   -- 1=Monday, 7=Sunday
    day_name TEXT NOT NULL,
    is_weekend INTEGER NOT NULL,    -- 0 or 1
    week_of_year INTEGER NOT NULL
);

-- =============================================
-- DimUser - User Dimension
-- =============================================
DROP TABLE IF EXISTS DimUser;
CREATE TABLE DimUser (
    user_key INTEGER PRIMARY KEY AUTOINCREMENT,
    source_user_id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    registration_date TEXT NOT NULL,
    gamification_level INTEGER DEFAULT 1,
    total_xp INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0
);

-- =============================================
-- DimTrack - Track/Goal Dimension
-- =============================================
DROP TABLE IF EXISTS DimTrack;
CREATE TABLE DimTrack (
    track_key INTEGER PRIMARY KEY AUTOINCREMENT,
    source_track_id TEXT NOT NULL UNIQUE,
    track_name TEXT NOT NULL,
    status TEXT NOT NULL,
    current_level INTEGER NOT NULL,
    target_level INTEGER NOT NULL,
    progress_percentage REAL NOT NULL
);

-- Add a special "No Track" row for tasks without a track
INSERT INTO DimTrack (track_key, source_track_id, track_name, status, current_level, target_level, progress_percentage)
VALUES (0, 'NO_TRACK', 'No Track Assigned', 'N/A', 0, 0, 0.0);
