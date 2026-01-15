-- =============================================
-- Sample Analytical Queries for Testing
-- =============================================

-- 1. Total Tasks by Completion Status
SELECT 
    CASE is_completed WHEN 1 THEN 'Completed' ELSE 'Pending' END AS status,
    COUNT(*) AS task_count
FROM FactTaskActivity
GROUP BY is_completed;

-- 2. Task Completion Rate by Priority
SELECT 
    p.priority_name,
    COUNT(*) AS total_tasks,
    SUM(f.is_completed) AS completed_tasks,
    ROUND(SUM(f.is_completed) * 100.0 / COUNT(*), 2) AS completion_rate
FROM FactTaskActivity f
JOIN DimPriority p ON f.priority_key = p.priority_key
GROUP BY p.priority_name
ORDER BY p.priority_order;

-- 3. Monthly Task Trend
SELECT 
    d.year,
    d.month_name,
    COUNT(*) AS tasks_created,
    SUM(f.is_completed) AS tasks_completed
FROM FactTaskActivity f
JOIN DimDate d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 4. Top 10 Users by Productivity
SELECT 
    u.name,
    u.gamification_level,
    COUNT(*) AS total_tasks,
    SUM(f.is_completed) AS completed_tasks,
    ROUND(AVG(f.time_to_complete_hours), 2) AS avg_completion_hours
FROM FactTaskActivity f
JOIN DimUser u ON f.user_key = u.user_key
GROUP BY u.user_key
ORDER BY completed_tasks DESC
LIMIT 10;

-- 5. Track Performance Analysis
SELECT 
    t.track_name,
    t.status,
    t.progress_percentage,
    COUNT(*) AS tasks_in_track,
    SUM(f.is_completed) AS completed_tasks
FROM FactTaskActivity f
JOIN DimTrack t ON f.track_key = t.track_key
WHERE t.track_key != 0  -- Exclude "No Track"
GROUP BY t.track_key
ORDER BY completed_tasks DESC;

-- 6. Productivity by Day of Week
SELECT 
    d.day_name,
    COUNT(*) AS tasks_completed,
    ROUND(AVG(f.time_to_complete_hours), 2) AS avg_hours
FROM FactTaskActivity f
JOIN DimDate d ON f.completion_date_key = d.date_key
WHERE f.is_completed = 1
GROUP BY d.day_of_week, d.day_name
ORDER BY d.day_of_week;

-- 7. Weekend vs Weekday Productivity
SELECT 
    CASE d.is_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*) AS tasks_completed,
    ROUND(AVG(f.time_to_complete_hours), 2) AS avg_hours
FROM FactTaskActivity f
JOIN DimDate d ON f.completion_date_key = d.date_key
WHERE f.is_completed = 1
GROUP BY d.is_weekend;
