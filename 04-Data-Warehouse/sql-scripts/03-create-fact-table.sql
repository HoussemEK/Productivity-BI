-- =============================================
-- FactTaskActivity - Main Fact Table
-- =============================================
DROP TABLE IF EXISTS FactTaskActivity;
CREATE TABLE FactTaskActivity (
    task_key INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key INTEGER NOT NULL,
    completion_date_key INTEGER,
    user_key INTEGER NOT NULL,
    track_key INTEGER NOT NULL DEFAULT 0,
    priority_key INTEGER NOT NULL,
    source_task_id TEXT NOT NULL UNIQUE,
    is_completed INTEGER NOT NULL DEFAULT 0,
    time_to_complete_hours REAL,
    
    FOREIGN KEY (date_key) REFERENCES DimDate(date_key),
    FOREIGN KEY (completion_date_key) REFERENCES DimDate(date_key),
    FOREIGN KEY (user_key) REFERENCES DimUser(user_key),
    FOREIGN KEY (track_key) REFERENCES DimTrack(track_key),
    FOREIGN KEY (priority_key) REFERENCES DimPriority(priority_key)
);

-- =============================================
-- Indexes for Query Performance
-- =============================================
CREATE INDEX idx_fact_date ON FactTaskActivity(date_key);
CREATE INDEX idx_fact_completion_date ON FactTaskActivity(completion_date_key);
CREATE INDEX idx_fact_user ON FactTaskActivity(user_key);
CREATE INDEX idx_fact_track ON FactTaskActivity(track_key);
CREATE INDEX idx_fact_priority ON FactTaskActivity(priority_key);
CREATE INDEX idx_fact_completed ON FactTaskActivity(is_completed);
